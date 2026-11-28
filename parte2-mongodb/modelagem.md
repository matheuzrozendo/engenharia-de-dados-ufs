sk_departamento_geradask_departamento_gerada# Parte 2 — Modelagem NoSQL com MongoDB

## 1. Objetivo

Mapear o banco de dados relacional Universidade para
o MongoDB, preservando as informações, os relacionamentos
e as restrições definidas no script SQL original.

O modelo relacional possui 16 tabelas.

## 2. Estratégia de modelagem

Inicialmente, utilizaremos uma coleção MongoDB para
cada tabela relacional.

Os relacionamentos serão representados por referências
entre documentos.

Essa abordagem facilita a correspondência com o
PostgreSQL e a futura integração usando Apache Hop.

## 3. Coleções principais

### usuarios

- \_id: CPF do usuário
- nome
- data_nascimento
- email: array
- telefone: array
- login
- senha

### estudantes

- \_id: matrícula do estudante
- cpf: referência ao usuário
- MC
- ano_ingresso

### cursos

- \_id: identificador do curso
- nome
- grau
- turno
- campus
- nivel

### vinculos

- \_id: identificador do vínculo
- mat_estudante: referência ao estudante
- curso: referência ao curso
- data_entrada
- status
- data_saida

## 4. Operações CRUD

Execute `python parte2-mongodb/crud.py` na raiz do projeto com
`pymongo`, `python-dotenv` e a variável `MONGO_URI` configurados.
O menu oferece as operações:

- CREATE: inserir documentos.
- READ: consultar documentos.
- UPDATE: atualizar documentos.
- DELETE: excluir documentos.

As quatro operações estão disponíveis para usuarios, estudantes, cursos e vinculos.
Para demonstrá-las, cadastre um usuário e um curso. Cadastre um estudante
usando o CPF do usuário e um vínculo usando a matrícula e o ID do curso.
Liste os vínculos, altere o status de um vínculo e liste novamente. Exclua
o vínculo e confira a listagem. Repita as operações para as demais entidades.

O CPF e a matrícula identificam usuários e estudantes. Cursos e vínculos
recebem IDs inteiros gerados pelo programa. As chaves são imutáveis no menu.
A coleção auxiliar `_controle_crud` guarda os contadores e coordena as
transações concorrentes do programa. O menu valida campos obrigatórios,
domínios, valores únicos e existência de referências. Na exclusão, aplica
as regras do SQL aos documentos dependentes dentro da mesma transação.
Por exemplo, excluir um curso define como nula a referência nos vínculos.
Essas verificações da aplicação se aplicam às escritas feitas pelo menu.

## 5. Demais coleções

### professores

- \_id: matrícula do professor
- cpf: referência ao usuário
- departamento: referência ao departamento
- formacao
- data_admissao
- tipo_jornada_trabalho
- salario

### departamentos

- \_id: código do departamento
- nome
- chefe: referência ao professor
- orcamento
- comissal

### disciplinas

- \_id: código da disciplina
- nome
- pre_req: referência a outra disciplina
- creditos
- depto_responsavel: referência ao departamento

### semestres

- \_id: combinação de ano e semestre
- ano
- semestre
- data_inicio
- data_fom

### projetos

- \_id: id_projeto
- descricao

### planos

- \_id: chave composta (mat_estudante, ano)
- id_projeto: referência à coleção projetos
- mat_professor: referência à coleção professores
- mat_estudante: referência à coleção estudantes
- ano

### salas

- \_id: id_sala
- descricao

### horarios

- \_id: id_horario
- dia
- slot

### turmas

- \_id: id_turma
- cod_disc: referência à coleção disciplinas (obrigatório)
- numero
- ano
- semestre

Restrições:

- Chave única: (cod_disc, numero, semestre, ano).
- (ano, semestre) referencia a coleção semestres.

### leciona

- \_id: chave composta (id_turma, mat_professor)
- id_turma: referência à coleção turmas (obrigatório)
- mat_professor: referência à coleção professores (obrigatório)

### alocacoes

- \_id: chave composta (id_turma, id_horario)
- id_turma
- id_horario
- id_sala

Restrições:

- Chave única: (id_horario, id_sala).

### cursa

- \_id: chave composta (mat_estudante, id_turma)
- mat_estudante: referência à coleção estudantes
- id_turma: referência à coleção turmas
- nota

## 6. Aplicação e conferência das restrições

Na raiz do projeto, execute `python parte2-mongodb/inicializar_mongo.py` para
instalar as regras. Para apenas conferir os documentos, as referências, os
validadores e os índices, use `python parte2-mongodb/inicializar_mongo.py --verificar`.
O inicializador verifica os dados existentes antes de alterar os metadados.
Uma incompatibilidade identifica a coleção a revisar. A execução pode ser repetida.

O arquivo `regras.py` define os domínios das 16 coleções. Os validadores
do MongoDB exigem os campos obrigatórios, conferem tipos, tamanhos, enumerações
e intervalos e rejeitam atributos desconhecidos. Datas SQL são representadas
à meia-noite UTC. O campo `data_fom` conserva a grafia do SQL original.
Uma disciplina admite créditos de 1 a 11 e um orçamento informado deve ser positivo.

Para chaves simples, o identificador SQL é o próprio `_id`. Nas cinco chaves
compostas, `_id` é um documento com os mesmos campos, valores e ordem de
`CHAVES_COMPOSTAS`. Por exemplo, um semestre tem
`{"_id": {"ano": 2024, "semestre": 1}, "ano": 2024, "semestre": 1}`.
Os índices únicos adicionais cobrem o login de usuário, o CPF em cada uma das
coleções de professores e estudantes e as combinações únicas de cursos, turmas
e alocações. Eles só incluem registros com todos os componentes preenchidos,
preservando o tratamento de NULL do PostgreSQL.

O MongoDB valida o conteúdo de cada documento e a unicidade dos índices.
Para referências entre coleções, o CRUD chama `validar_referencias` dentro da
transação de escrita. Escritas diretas no Atlas podem criar referências órfãs.
O importador valida as referências do conjunto carregado antes do commit,
inclusive ciclos como professor/departamento, e coordena as escritas
com o CRUD pelo registro de controle. A auditoria do inicializador também detecta
referências órfãs já gravadas. O SQL de origem declara para alocações a chave
primária composta e a combinação única de horário/sala, sem declarar FKs.

## 7. Carga inicial

Na raiz do projeto, execute `python parte2-mongodb/importar_mongo.py` para
comparar as 16 tabelas do esquema `universidade_completa` no PostgreSQL com o
banco `universidade` no Atlas. A origem é o estado atual do PostgreSQL, incluindo
os dados do dump que já foram carregados nele e as alterações da Parte 1.
O programa usa as mesmas variáveis de conexão dos dois CRUDs.

Para efetivar a carga, acrescente `--aplicar`. Documentos idênticos são
ignorados e documentos exclusivos do MongoDB são preservados. Uma chave já
ocupada por dados diferentes interrompe a carga para revisão. A opção de
gravação faz as inserções em uma única transação para o volume do trabalho.
