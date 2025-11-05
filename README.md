# Relatório Paginado com Flask e SQL Server
Projeto foi desenvolvido em na linguagem Python, usando Microsoft Copilot FREE direto no navegador Edge.
Pode ser usado como modelo para criar relatórios personalizados.
É uma aplicação Flask para gerar relatórios paginados a partir de um banco SQL Server, com suporte a login, exportação para PDF/Excel e filtros dinâmicos.

## ✅ Pré-requisitos
- Python 3.8+
- SQL Server instalado e acessível
- Driver ODBC para SQL Server

## 📂 Estrutura do Projeto
pySQLServerReports/
├── static/
│   ├── style.css
├── templates/
│   ├── com-css-static/
│   │   ├── login.html
│   │   ├── relatorio.html
│   ├── sem-css/
│   │   ├── login.html
│   │   ├── relatorio.html
│   ├── login.html
│   └── relatorio.html
├── app_secure_csrf.py
├── .env.example
├── estrutura-projeto.png
├── requirements.txt
└── README.md

## 🔐 Configuração
Aviso 1
    As subpastas (com-css-static, sem-css) contidas na pasta templates são para backup.
    Os arquivos (login.html, relatorio.html) na raiz de templates são em execução no aplicativos.
    Caso desejar testar COM e SEM layouts CSS basta copiar e colar os respectivos arquivos das subpastas para raiz de templates.

Aviso 2
    Lembre de aterar o arquivo app.py e preencher os dados reais de acesso ao seu Banco de Dados, em:
    DB_CONFIG = {
        'driver': '{ODBC Driver 17 for SQL Server}',
        'server': 'NomeDaInstanciaSQL', (exemplo: localhost, nomedopc\nomedainstancia, IP)
        'database': 'NomeDoBancoDeDados',
        'username': 'NomeDoUsuarioDoBancoDeDados',
        'password': 'SenhaDoUsuarioDoBancoDeDados'
    }

Aviso 3
    Por padrão o aplicativo é executado em MODO DE DESENVOVIMENO, debug=True
    Assim, casso ocorra algum erro é exibido na tela ( navegador ) para o usuário.
    Depois que você acabar de desenvolver e for colocar a versão final em MODOD DE PRODUÇÃO altere debug=False.

Aviso 4
    Por padrão o SQL Sever normalmente instalado com COLLATION = "ENU", ou seja, idioma em inglês que não tem acentuação.
    Como esse projeto de estudo/modelo visa EXPORTAR DADOS para EXCEL.
    Isso implica que a coluna VALOR, segue o idioma do banco de dados que no caso ENU, logo o separador de decimal é o ponto "."
    
    Para apresentar em tela e exportar a coluna VALOR, no idioma PT-BR a forma mais fácil é já trazer resultado formatado na Query.
    Exemplo:
    Valor = 1.00 (ENU)     >> 1,00
    Valor = 10.00 (ENU)    >> 10,00
    Valor = 100.00 (ENU)   >> 100,00
    Valor = 1000.00 (ENU)  >> 1.000,00
    Valor = 10000.00 (ENU) >> 10.000,00
    
    Você pode ver isso em:
    # Buscar registros paginados
    data_query = f"SELECT id, nome, FORMAT(valor, 'N', 'pt-br') AS valor, UF, Cidade {query_base} 

## 📦 Instalação
```bash / terminal
pip install -r requirements.txt
```

## ▶️ Execução
### Opção 1: Rodar diretamente
```bash / terminal
python app.py
```
