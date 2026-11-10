# Parte 2 — Modelagem NoSQL com MongoDB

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
- _id: CPF do usuário
- nome
- data_nascimento
- email: array
- telefone: array
- login
- senha

### estudantes
- _id: matrícula do estudante
- cpf: referência ao usuário
- MC
- ano_ingresso

### cursos
- _id: identificador do curso
- nome
- grau
- turno
- campus
- nivel

### vinculos
- _id: identificador do vínculo
- mat_estudante: referência ao estudante
- curso: referência ao curso
- data_entrada
- status
- data_saida

## 4. Operações CRUD

Serão implementadas as operações:
- CREATE: inserir documentos.
- READ: consultar documentos.
- UPDATE: atualizar documentos.
- DELETE: excluir documentos.

As quatro operações serão implementadas para
usuarios, estudantes, cursos e vinculos.

## 5. Demais coleções

### professores
- _id: matrícula do professor
- cpf: referência ao usuário
- departamento: referência ao departamento
- formacao
- data_admissao
- tipo_jornada_trabalho
- salario

### departamentos
- _id: código do departamento
- nome
- chefe: referência ao professor
- orcamento
- comissal

### disciplinas
- _id: código da disciplina
- nome
- pre_req: referência a outra disciplina
- creditos
- depto_responsavel: referência ao departamento

### semestres
- _id: combinação de ano e semestre
- ano
- semestre
- data_inicio
- data_fom

### projetos
- _id: id_projeto
- descricao

### planos
- _id: chave composta (mat_estudante, ano)
- id_projeto: referência à coleção projetos
- mat_professor: referência à coleção professores
- mat_estudante: referência à coleção estudantes
- ano

### salas
- _id: id_sala
- descricao

### horarios
- _id: id_horario
- dia
- slot
