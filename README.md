# Engenharia de Dados — UFS

Trabalho prático da disciplina de Engenharia de Dados da Universidade Federal de Sergipe (UFS). O projeto abrange a modelagem relacional, modelagem NoSQL e processos de ETL para construção de um Data Warehouse com base em dados acadêmicos abertos da universidade.

---

## 📁 Estrutura do Projeto

O repositório é dividido em três etapas principais:

```text
engenharia-de-dados-ufs/
├── csvs/                  # Bases de dados públicas da UFS (docentes, turmas, componentes, etc.)
├── parte1-postgresql/     # Banco relacional e operações CRUD via CLI em Python
├── parte2-mongodb/        # Modelagem NoSQL, importação, validações e CRUD no MongoDB
└── parte3-apache-hop/     # Pipelines de ETL e Data Warehouse (Fato e Dimensões)
```

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3
- **Bancos de Dados:** PostgreSQL e MongoDB
- **ETL / Data Integration:** Apache Hop
- **Bibliotecas Python Principais:** `psycopg2`, `pymongo`, `python-dotenv`

---

## 🚀 Como Executar

### Pré-requisitos
- Python instalado
- Acesso ou instâncias locais do **PostgreSQL** e **MongoDB**
- **Apache Hop** (para execução dos pipelines)

Instale as dependências Python necessárias:
```bash
pip install psycopg2-binary pymongo python-dotenv
```

---

### 1. Parte 1 — PostgreSQL
Responsável pela manipulação do banco relacional por meio de uma interface interativa de terminal (CRUD de Usuários, Professores, Turmas e Atribuições).

1. Crie um arquivo `.env` na raiz ou dentro de `parte1-postgresql/` com suas credenciais:
   ```env
   DB_HOST=seu_host
   DB_NAME=seu_banco
   DB_USER=seu_usuario
   DB_PASSWORD=sua_senha
   DB_PORT=5432
   ```
2. Execute o script:
   ```bash
   python parte1-postgresql/post.py
   ```

---

### 2. Parte 2 — MongoDB
Responsável pela modelagem documental, criação das coleções e operações no MongoDB.

1. Execute a inicialização e regras de validação:
   ```bash
   python parte2-mongodb/inicializar_mongo.py
   ```
2. Importe os dados:
   ```bash
   python parte2-mongodb/importar_mongo.py
   ```
3. Para testar o menu CRUD:
   ```bash
   python parte2-mongodb/crud.py
   ```

---

### 3. Parte 3 — Apache Hop (ETL & Data Warehouse)
Construção do Data Warehouse dimensional (modelo estrela):
- **Dimensões:** `dim_departamento`, `dim_disciplina`, `dim_professor`, `dim_semestre`
- **Fato:** `fato_turma`

Para executar:
1. Abra o **Apache Hop GUI**.
2. Abra o projeto localizado na pasta `parte3-apache-hop`.
3. Configure as conexões de banco de dados (`POSTGRES_ORIGEM` e `POSTGRES_DW`).
4. Execute o workflow principal: `workflow/etl_principal.hwf`.
