"""Importa o esquema universidade_completa para as coleções do projeto."""

import argparse
import os
from contextlib import closing
from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql
from psycopg2.extras import RealDictCursor
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from inicializar_mongo import configurar
from regras import CAMPOS, CHAVES_COMPOSTAS, REFERENCIAS


# Para as PKs compostas, os campos e sua ordem vêm de regras.py.
TABELAS = {
    "usuarios": ("usuario", "cpf"), "professores": ("professor", "mat_professor"),
    "departamentos": ("departamento", "cod_depto"), "cursos": ("curso", "idcurso"),
    "estudantes": ("estudante", "mat_estudante"), "vinculos": ("vinculo", "idvinculo"),
    "projetos": ("projeto", "id_projeto"), "planos": ("plano", None),
    "disciplinas": ("disciplina", "cod_disc"), "semestres": ("semestre", None),
    "salas": ("sala", "id_sala"), "horarios": ("horario", "id_horario"),
    "turmas": ("turma", "id_turma"), "leciona": ("leciona", None),
    "alocacoes": ("alocacao", None), "cursa": ("cursa", None),
}


def documento_mongo(colecao, linha):
    doc = {}
    for campo, valor in linha.items():
        if isinstance(valor, Decimal):
            if valor != valor.to_integral_value():
                raise ValueError(f"{colecao}.{campo}: valor fracionário inesperado.")
            valor = int(valor)
        elif type(valor) is date:
            valor = datetime.combine(valor, time.min)
        doc["MC" if campo == "mc" else campo] = valor
    pk = TABELAS[colecao][1]
    if pk is None:
        doc["_id"] = {campo: doc[campo] for campo in CHAVES_COMPOSTAS[colecao]}
    else:
        doc["_id"] = doc.pop(pk)
    return doc


def ler_origem():
    dados = {}
    with closing(psycopg2.connect(host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
                                  dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
                                  password=os.environ["DB_PASSWORD"], connect_timeout=10)) as conn:
        conn.set_session(readonly=True, isolation_level="REPEATABLE READ")
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            for colecao, (tabela, _) in TABELAS.items():
                cursor.execute(sql.SQL("SELECT * FROM {}.{}").format(
                    sql.Identifier("universidade_completa"), sql.Identifier(tabela)))
                dados[colecao] = [documento_mongo(colecao, linha) for linha in cursor]
    return dados


def chave_busca(identificador):
    return tuple(identificador.items()) if isinstance(identificador, dict) else identificador


def carregar(banco, dados, sessao, aplicar):
    if aplicar:
        banco["_controle_crud"].update_one({"_id": "escrita"}, {"$inc": {"versao": 1}},
                                           upsert=True, session=sessao)
    resumo = {}
    chaves = {}
    for nome, documentos in dados.items():
        existentes = {chave_busca(doc["_id"]): doc for doc in banco[nome].find({}, session=sessao)}
        chaves[nome] = set(existentes)
        novos = []
        for doc in documentos:
            chave = chave_busca(doc["_id"])
            atual = existentes.get(chave)
            if atual is None:
                novos.append(doc)
            elif any(atual.get(c) != doc.get(c) for c in CAMPOS[nome]):
                raise ValueError(f"{nome}: a chave {chave} tem dados diferentes no MongoDB. Carga interrompida.")
            chaves[nome].add(chave)
        if aplicar and novos:
            banco[nome].insert_many(novos, session=sessao)
        resumo[nome] = (len(documentos), len(novos))

    # Conferir o conjunto completo também cobre referências circulares.
    for nome, referencias in REFERENCIAS.items():
        for doc in dados[nome]:
            for campos, destino in referencias.items():
                valores = {campo: doc[campo] for campo in campos}
                if None in valores.values():
                    continue
                chave = doc[campos[0]] if len(campos) == 1 else chave_busca(valores)
                if chave not in chaves[destino]:
                    raise ValueError(f"{nome}: referência ausente em {destino}.")
    return resumo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aplicar", action="store_true", help="Gravar os registros novos em uma transação.")
    aplicar = parser.parse_args().aplicar
    pasta = Path(__file__).resolve().parent
    load_dotenv(pasta.parent / "parte1-postgresql" / ".env")
    load_dotenv(pasta / ".env")
    dados = ler_origem()
    with MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=10000) as cliente:
        banco = cliente["universidade"]
        configurar(banco, somente_verificar=True)
        with cliente.start_session() as sessao:
            resumo = sessao.with_transaction(lambda s: carregar(banco, dados, s, aplicar))
    print("Carga concluída." if aplicar else "Prévia concluída. Nenhum documento gravado.")
    for nome, (total, novos) in resumo.items():
        print(f"{nome}: origem={total}, novos={novos}, já idênticos={total - novos}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError) as erro:
        raise SystemExit(str(erro)) from None
    except (psycopg2.Error, PyMongoError) as erro:
        # Detalhes de erros dos drivers podem conter a URI ou documentos inteiros.
        raise SystemExit(f"Falha na importação: {type(erro).__name__} (código {getattr(erro, 'code', None)}).") from None
