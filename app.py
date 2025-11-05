
from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify
import pyodbc
import bcrypt
import io
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
import math

app = Flask(__name__)
app.secret_key = 'chave-super-secreta'

DB_CONFIG = {
    'driver': '{ODBC Driver 17 for SQL Server}',
    'server': 'NomeDaInstanciaSQL',
    'database': 'NomeDoBancoDeDados',
    'username': 'NomeDoUsuarioDoBancoDeDados',
    'password': 'SenhaDoUsuarioDoBancoDeDados'
}

def get_connection():
    return pyodbc.connect(
        f"DRIVER={DB_CONFIG['driver']};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"UID={DB_CONFIG['username']};"
        f"PWD={DB_CONFIG['password']}"
    )

USUARIO = 'admin'
HASH_SENHA = bcrypt.hashpw(b'1234', bcrypt.gensalt())

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['usuario']
        senha = request.form['senha'].encode('utf-8')
        if usuario == USUARIO and bcrypt.checkpw(senha, HASH_SENHA):
            session['logado'] = True
            return redirect(url_for('relatorio', pagina=1))
    return render_template('login.html')

@app.before_request
def checar_login():
    if request.endpoint not in ['login', 'static', 'autocomplete'] and 'logado' not in session:
        return redirect(url_for('login'))

@app.route('/relatorio')
@app.route('/relatorio/<int:pagina>')
def relatorio(pagina=1):
    conn = get_connection()

    # Filtros e busca rápida
    id_filtro = request.args.get('id')
    nome_filtro = request.args.get('nome')
    uf_filtro = request.args.get('uf')
    cidade_filtro = request.args.get('cidade')
    valor_min = request.args.get('valor_min')
    valor_max = request.args.get('valor_max')
    busca_rapida = request.args.get('busca')

    query_base = "FROM SuaTabela WHERE 1=1"
    params = []

    if id_filtro:
        query_base += " AND id = ?"
        params.append(id_filtro)
    if nome_filtro:
        query_base += " AND nome LIKE ?"
        params.append(f"%{nome_filtro}%")
    if uf_filtro:
        query_base += " AND UF = ?"
        params.append(uf_filtro)
    if cidade_filtro:
        query_base += " AND Cidade LIKE ?"
        params.append(f"%{cidade_filtro}%")
    if valor_min:
        query_base += " AND valor >= ?"
        params.append(valor_min)
    if valor_max:
        query_base += " AND valor <= ?"
        params.append(valor_max)
    if busca_rapida:
        query_base += " AND (nome LIKE ? OR Cidade LIKE ?)"
        params.append(f"%{busca_rapida}%")
        params.append(f"%{busca_rapida}%")

    # Contar total de registros com filtros
    count_query = f"SELECT COUNT(*) {query_base}"
    cursor = conn.cursor()
    cursor.execute(count_query, params)
    total_registros = cursor.fetchone()[0]

    itens_por_pagina = 25
    total_paginas = math.ceil(total_registros / itens_por_pagina)
    offset = (pagina - 1) * itens_por_pagina

    # Buscar registros paginados
    data_query = f"SELECT id, nome, FORMAT(valor, 'N', 'pt-br') AS valor, UF, Cidade {query_base} ORDER BY id OFFSET {offset} ROWS FETCH NEXT {itens_por_pagina} ROWS ONLY"
    cursor.execute(data_query, params)
    dados = cursor.fetchall()

    return render_template('relatorio.html', dados=dados, pagina=pagina, total_paginas=total_paginas, filtros=request.args)

@app.route('/autocomplete')
def autocomplete():
    termo = request.args.get('term', '')
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT TOP 10 nome FROM SuaTabela WHERE nome LIKE ? UNION SELECT TOP 10 Cidade FROM SuaTabela WHERE Cidade LIKE ?", (f"%{termo}%", f"%{termo}%"))
    resultados = [row[0] for row in cursor.fetchall()]
    return jsonify(resultados)

def obter_dados_filtrados():
    conn = get_connection()
    id_filtro = request.args.get('id')
    nome_filtro = request.args.get('nome')
    uf_filtro = request.args.get('uf')
    cidade_filtro = request.args.get('cidade')
    valor_min = request.args.get('valor_min')
    valor_max = request.args.get('valor_max')
    busca_rapida = request.args.get('busca')

    query = "SELECT id, nome, valor, UF, Cidade FROM SuaTabela WHERE 1=1"
    params = []

    if id_filtro:
        query += " AND id = ?"
        params.append(id_filtro)
    if nome_filtro:
        query += " AND nome LIKE ?"
        params.append(f"%{nome_filtro}%")
    if uf_filtro:
        query += " AND UF = ?"
        params.append(uf_filtro)
    if cidade_filtro:
        query += " AND Cidade LIKE ?"
        params.append(f"%{cidade_filtro}%")
    if valor_min:
        query += " AND valor >= ?"
        params.append(valor_min)
    if valor_max:
        query += " AND valor <= ?"
        params.append(valor_max)
    if busca_rapida:
        query += " AND (nome LIKE ? OR Cidade LIKE ?)"
        params.append(f"%{busca_rapida}%")
        params.append(f"%{busca_rapida}%")

    query += " ORDER BY id"
    return pd.read_sql(query, conn, params=params)

def gerar_pdf(df, filename):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica", 12)
    c.drawString(100, 750, "Relatório em PDF")

    y = 720
    colunas = df.columns.tolist()
    c.drawString(100, y, " | ".join(colunas))
    y -= 20

    for _, row in df.iterrows():
        linha_texto = " | ".join([str(valor) for valor in row.tolist()])
        c.drawString(100, y, linha_texto)
        y -= 20
        if y < 50:
            c.showPage()
            c.setFont("Helvetica", 12)
            y = 750
    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype='application/pdf')

def gerar_excel(df, filename):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Relatorio')
    buffer.seek(0)

    wb = load_workbook(buffer)
    ws = wb.active
    ws.freeze_panes = 'A2'

    header_fill = PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')

    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max_length + 2

    tab = Table(displayName="RelatorioTable", ref=ws.dimensions)
    style = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True, showColumnStripes=False)
    tab.tableStyleInfo = style
    ws.add_table(tab)

    new_buffer = io.BytesIO()
    wb.save(new_buffer)
    new_buffer.seek(0)

    return send_file(new_buffer, as_attachment=True, download_name=filename, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@app.route('/export/pdf')
def export_pdf():
    conn = get_connection()
    query = "SELECT id, nome, valor, UF, Cidade FROM SuaTabela ORDER BY nome"
    df = pd.read_sql(query, conn)
    return gerar_pdf(df, 'relatorio.pdf')

@app.route('/export/excel')
def export_excel():
    conn = get_connection()
    query = "SELECT id, nome, valor, UF, Cidade FROM SuaTabela ORDER BY nome"
    df = pd.read_sql(query, conn)
    return gerar_excel(df, 'relatorio.xlsx')

@app.route('/export/pdf_filtrado')
def export_pdf_filtrado():
    df = obter_dados_filtrados()
    return gerar_pdf(df, 'relatorio_filtrado.pdf')

@app.route('/export/excel_filtrado')
def export_excel_filtrado():
    df = obter_dados_filtrados()
    return gerar_excel(df, 'relatorio_filtrado.xlsx')

if __name__ == '__main__':
    app.run(debug=True)
