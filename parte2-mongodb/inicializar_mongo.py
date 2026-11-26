"""Configura ou verifica as restrições do banco universidade."""

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

from regras import CAMPOS, REFERENCIAS, UNICOS, filtro_indice, validador, validar_referencias


def verificar_dados(banco, existentes):
    for nome in CAMPOS:
        if nome not in existentes:
            continue
        colecao = banco[nome]
        if colecao.find_one({"$nor": [validador(nome)]}, {"_id": 1}) is not None:
            raise ValueError(f"{nome}: há documento incompatível com o esquema.")
        if nome in UNICOS:
            grupo = {campo: "$" + campo for campo in UNICOS[nome]}
            duplicados = colecao.aggregate([
                {"$match": filtro_indice(nome)}, {"$group": {"_id": grupo, "n": {"$sum": 1}}},
                {"$match": {"n": {"$gt": 1}}}, {"$limit": 1},
            ])
            if next(duplicados, None) is not None:
                raise ValueError(f"{nome}: há duplicatas em {', '.join(UNICOS[nome])}.")
        if nome in REFERENCIAS:
            projecao = {campo: 1 for campos in REFERENCIAS[nome] for campo in campos}
            for documento in colecao.find({}, projecao):
                validar_referencias(banco, nome, documento)


def configurar(banco, somente_verificar=False):
    existentes = set(banco.list_collection_names())
    verificar_dados(banco, existentes)
    for nome in CAMPOS:
        opcoes = {"validator": validador(nome), "validationLevel": "strict", "validationAction": "error"}
        if nome not in existentes:
            if somente_verificar:
                raise ValueError(f"{nome}: coleção ausente.")
            banco.create_collection(nome, **opcoes)
        else:
            atuais = banco[nome].options()
            if any(atuais.get(campo) != valor for campo, valor in opcoes.items()):
                if somente_verificar:
                    raise ValueError(f"{nome}: validador divergente ou ausente.")
                banco.command("collMod", nome, **opcoes)
        if nome in UNICOS:
            chaves = [(campo, 1) for campo in UNICOS[nome]]
            filtro = filtro_indice(nome)
            indices = banco[nome].list_indexes()
            instalado = any(list(i["key"].items()) == chaves and i.get("unique")
                            and i.get("partialFilterExpression") == filtro for i in indices)
            if not instalado:
                if somente_verificar:
                    raise ValueError(f"{nome}: índice único ausente.")
                banco[nome].create_index(chaves, unique=True, partialFilterExpression=filtro)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", action="store_true", help="Somente conferir os dados e as regras instaladas.")
    argumentos = parser.parse_args()
    load_dotenv(Path(__file__).with_name(".env"))
    with MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=10000) as cliente:
        configurar(cliente["universidade"], argumentos.verificar)
    print("Restrições conferidas nas 16 coleções.")
