"""Domínios, chaves e referências do esquema universidade_completa."""


def texto(limite):
    return {"bsonType": "string", "maxLength": limite}


def inteiro(minimo, maximo):
    return {"bsonType": ["int", "long"], "minimum": minimo, "maximum": maximo}


def escolhas(*valores):
    return {"bsonType": "string", "enum": list(valores)}


CPF = inteiro(-(10**13 - 1), 10**13 - 1)
INT = inteiro(-(2**31), 2**31 - 1)
SMALLINT = inteiro(-32768, 32767)
MATRICULA = texto(7)
REAL = {"bsonType": ["double", "int", "long"]}
DATA = {"bsonType": "date"}
TEXTOS = {"bsonType": "array", "items": {"bsonType": ["string", "null"]}}
DESCRICAO = {"bsonType": "string"}
GRAUS = ("Bacharelado", "Licenciatura Plena")
TURNOS = ("Matutino", "Vespertino", "Noturno", "Turno Indefinido")
NIVEIS = ("Graduação", "Mestrado", "Doutorado", "Lato")
STATUS = ("Ativo", "Cancelada", "Formando", "Graduado")

CAMPOS = {
    "usuarios": dict(_id=CPF, nome=texto(100), data_nascimento=DATA, email=TEXTOS,
                     telefone=TEXTOS, login=texto(45), senha=texto(32)),
    "professores": dict(_id=MATRICULA, cpf=CPF, departamento=texto(5),
                        formacao=escolhas("Graduação", "Especialização", "Mestrado", "Doutorado"),
                        data_admissao=DATA, tipo_jornada_trabalho=escolhas("20h", "40h", "DE"),
                        salario=REAL),
    "departamentos": dict(_id=texto(5), nome=texto(50), chefe=MATRICULA,
                          orcamento={**REAL, "minimum": 0, "exclusiveMinimum": True}, comissal=REAL),
    "cursos": dict(_id=INT, nome=texto(100), grau=escolhas(*GRAUS), turno=escolhas(*TURNOS),
                   campus=texto(100), nivel=escolhas(*NIVEIS)),
    "estudantes": dict(_id=MATRICULA, cpf=CPF, MC=inteiro(-99, 99), ano_ingresso=INT),
    "vinculos": dict(_id=INT, mat_estudante=MATRICULA, curso=INT,
                     data_entrada=DATA, status=escolhas(*STATUS), data_saida=DATA),
    "projetos": dict(_id=INT, descricao=DESCRICAO),
    "planos": dict(mat_estudante=MATRICULA, ano=INT, id_projeto=INT, mat_professor=MATRICULA),
    "disciplinas": dict(_id=texto(8), nome=texto(40), pre_req=texto(8),
                        creditos=inteiro(1, 11), depto_responsavel=texto(5)),
    "semestres": dict(ano=SMALLINT, semestre=SMALLINT, data_inicio=DATA, data_fom=DATA),
    "salas": dict(_id=INT, descricao=DESCRICAO),
    "horarios": dict(_id=INT, dia=texto(15), slot=SMALLINT),
    "turmas": dict(_id=INT, cod_disc=texto(8), numero=INT, ano=SMALLINT, semestre=SMALLINT),
    "leciona": dict(id_turma=INT, mat_professor=MATRICULA),
    "alocacoes": dict(id_turma=INT, id_horario=INT, id_sala=INT),
    "cursa": dict(mat_estudante=MATRICULA, id_turma=INT, nota=REAL),
}
OBRIGATORIOS = {
    "usuarios": ("nome",), "departamentos": ("nome",), "cursos": ("nome", "turno"),
    "disciplinas": ("nome",), "horarios": ("dia", "slot"), "turmas": ("cod_disc",),
}
CHAVES_COMPOSTAS = {
    "planos": ("mat_estudante", "ano"), "semestres": ("ano", "semestre"),
    "leciona": ("id_turma", "mat_professor"), "alocacoes": ("id_turma", "id_horario"),
    "cursa": ("mat_estudante", "id_turma"),
}
UNICOS = {
    "usuarios": ("login",), "professores": ("cpf",), "estudantes": ("cpf",),
    "cursos": ("nome", "turno", "campus", "nivel"),
    "turmas": ("cod_disc", "numero", "semestre", "ano"), "alocacoes": ("id_horario", "id_sala"),
}

# Cada referência aponta para o _id do destino. A FK composta segue MATCH SIMPLE.
REFERENCIAS = {
    "professores": {("cpf",): "usuarios", ("departamento",): "departamentos"},
    "departamentos": {("chefe",): "professores"},
    "estudantes": {("cpf",): "usuarios"},
    "vinculos": {("curso",): "cursos", ("mat_estudante",): "estudantes"},
    "planos": {("id_projeto",): "projetos", ("mat_professor",): "professores",
               ("mat_estudante",): "estudantes"},
    "disciplinas": {("pre_req",): "disciplinas", ("depto_responsavel",): "departamentos"},
    "turmas": {("cod_disc",): "disciplinas", ("ano", "semestre"): "semestres"},
    "leciona": {("id_turma",): "turmas", ("mat_professor",): "professores"},
    "cursa": {("mat_estudante",): "estudantes", ("id_turma",): "turmas"},
}


def validador(colecao):
    composta = CHAVES_COMPOSTAS.get(colecao, ())
    obrigatorios = ["_id", *composta, *OBRIGATORIOS.get(colecao, ())]
    propriedades = {}
    condicoes = []
    for nome, dominio in CAMPOS[colecao].items():
        propriedades[nome] = dominio if nome in obrigatorios else {"anyOf": [dominio, {"bsonType": "null"}]}
        if dominio == DATA:
            # SQL DATE é representado por meia-noite UTC em BSON.
            millis = {"$convert": {"input": "$" + nome, "to": "long", "onError": None, "onNull": 0}}
            condicoes.append({"$eq": [{"$mod": [millis, 86400000]}, 0]})
    if composta:
        propriedades["_id"] = {"bsonType": "object"}
        condicoes.append({"$eq": ["$_id", {campo: "$" + campo for campo in composta}]})
    regra = {"$jsonSchema": {"bsonType": "object", "required": obrigatorios,
                             "properties": propriedades, "additionalProperties": False}}
    if condicoes:
        regra["$expr"] = {"$and": condicoes}
    return regra


def filtro_indice(colecao):
    # UNIQUE no PostgreSQL permite repetição quando alguma coluna é NULL.
    return {campo: {"$type": CAMPOS[colecao][campo]["bsonType"]} for campo in UNICOS[colecao]}


def validar_referencias(banco, colecao, documento, sessao=None):
    for campos, destino in REFERENCIAS.get(colecao, {}).items():
        chave = {campo: documento.get(campo) for campo in campos}
        if None in chave.values():
            continue
        identificador = chave[campos[0]] if len(campos) == 1 else chave
        if banco[destino].find_one({"_id": identificador}, {"_id": 1}, session=sessao) is None:
            raise ValueError(f"{colecao} ({', '.join(campos)}): referência ausente em {destino}.")
