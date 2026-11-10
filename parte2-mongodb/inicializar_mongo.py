import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(Path(__file__).with_name(".env"))

colecoes = [
    "usuarios",
    "professores",
    "departamentos",
    "cursos",
    "estudantes",
    "vinculos",
    "projetos",
    "planos",
    "disciplinas",
    "semestres",
    "salas",
    "horarios",
    "turmas",
    "leciona",
    "alocacoes",
    "cursa"
]

with MongoClient(os.environ["MONGO_URI"]) as cliente:
    cliente.admin.command("ping")

    banco = cliente["universidade"]
    existentes = set(banco.list_collection_names())

    for nome in colecoes:
        if nome not in existentes:
            banco.create_collection(nome)
            print(f"Coleção criada: {nome}")
        else:
            print(f"Coleção já existe: {nome}")

    print("\nTotal de coleções:", len(banco.list_collection_names()))
