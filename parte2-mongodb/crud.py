"""CRUD interativo das quatro entidades da Parte 2."""

import os
from datetime import date, datetime
from getpass import getpass
from pathlib import Path
from pprint import pprint

from dotenv import load_dotenv
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError


def inteiro(valor):
    numero = int(valor)
    if not -(2**31) <= numero < 2**31:
        raise ValueError("Inteiro fora do intervalo SQL.")
    return numero


def texto(limite):
    def converter(valor):
        if len(valor) > limite:
            raise ValueError(f"Máximo de {limite} caracteres.")
        return valor
    return converter


def cpf(valor):
    if not valor.isascii() or not valor.isdigit() or len(valor) > 13:
        raise ValueError("Informe um CPF numérico de até 13 dígitos.")
    return int(valor)


def media(valor):
    numero = inteiro(valor)
    if abs(numero) > 99:
        raise ValueError("MC deve caber em DECIMAL(2,0).")
    return numero


def opcoes(*permitidos):
    def converter(valor):
        for item in permitidos:
            if item.casefold() == valor.casefold():
                return item
        raise ValueError("Valores aceitos: " + ", ".join(permitidos))
    return converter


def data(valor):
    return datetime.combine(date.fromisoformat(valor), datetime.min.time())


def lista(valor):
    return [item.strip() for item in valor.split(",") if item.strip()]


CHAVES = {"usuarios": cpf, "estudantes": texto(7), "cursos": inteiro, "vinculos": inteiro}
CAMPOS = {
    "usuarios": {"nome": texto(100), "data_nascimento": data, "email": lista,
                 "telefone": lista, "login": texto(45), "senha": texto(32)},
    "estudantes": {"cpf": cpf, "MC": media, "ano_ingresso": inteiro},
    "cursos": {"nome": texto(100), "grau": opcoes("Bacharelado", "Licenciatura Plena"),
               "turno": opcoes("Matutino", "Vespertino", "Noturno", "Turno Indefinido"),
               "campus": texto(100), "nivel": opcoes("Graduação", "Mestrado", "Doutorado", "Lato")},
    "vinculos": {"mat_estudante": texto(7), "curso": inteiro, "data_entrada": data,
                 "status": opcoes("Ativo", "Cancelada", "Formando", "Graduado"), "data_saida": data},
}
OBRIGATORIOS = {"usuarios": ("nome",), "cursos": ("nome", "turno")}
REFERENCIAS = {"estudantes": {"cpf": "usuarios"},
               "vinculos": {"mat_estudante": "estudantes", "curso": "cursos"}}
UNICOS = {"usuarios": ("login",), "estudantes": ("cpf",),
          "cursos": ("nome", "turno", "campus", "nivel")}


def gravar(banco, sessao, entidade, acao, chave, campos):
    # Serializa os escritores deste CRUD para evitar corrida entre referência e exclusão.
    controle = banco["_controle_crud"]
    controle.update_one({"_id": "escrita"}, {"$inc": {"versao": 1}}, upsert=True, session=sessao)
    colecao = banco[entidade]
    filtro = {"_id": chave}
    antigo = colecao.find_one(filtro, session=sessao) if chave is not None else None
    if acao != "criar" and antigo is None:
        raise ValueError("Registro não encontrado.")

    if acao == "excluir":
        dependentes = {"usuarios": [("estudantes", "cpf"), ("professores", "cpf")],
                       "estudantes": [("vinculos", "mat_estudante")],
                       "cursos": [("vinculos", "curso")]}
        if entidade == "estudantes":
            if banco.planos.find_one({"mat_estudante": chave}, session=sessao):
                raise ValueError("O estudante integra a chave de um plano. Remova o plano primeiro.")
            banco.cursa.delete_many({"mat_estudante": chave}, session=sessao)
        for destino, campo in dependentes.get(entidade, []):
            banco[destino].update_many({campo: chave}, {"$set": {campo: None}}, session=sessao)
        colecao.delete_one(filtro, session=sessao)
        return chave

    documento = {**(antigo or {}), **campos}
    for campo in OBRIGATORIOS.get(entidade, ()):
        if documento.get(campo) is None:
            raise ValueError(f"{campo} é obrigatório.")
    for campo, destino in REFERENCIAS.get(entidade, {}).items():
        valor = documento.get(campo)
        if valor is not None and not banco[destino].find_one({"_id": valor}, {"_id": 1}, session=sessao):
            raise ValueError(f"{campo}: registro inexistente em {destino}.")
    unicos = UNICOS.get(entidade, ())
    if unicos and all(documento.get(c) is not None for c in unicos):
        consulta = {c: documento[c] for c in unicos}
        if acao == "atualizar":
            consulta["_id"] = {"$ne": chave}
        if colecao.find_one(consulta, {"_id": 1}, session=sessao):
            raise ValueError("Já existe registro com o mesmo valor de " + ", ".join(unicos))
    if acao == "atualizar":
        colecao.update_one(filtro, {"$set": campos}, session=sessao)
    else:
        if chave is None:
            maior = colecao.find_one({}, {"_id": 1}, sort=[("_id", -1)], session=sessao)
            controle.update_one({"_id": entidade}, {"$max": {"ultimo": maior["_id"] if maior else 0}},
                                upsert=True, session=sessao)
            contador = controle.find_one_and_update({"_id": entidade}, {"$inc": {"ultimo": 1}},
                                                    return_document=ReturnDocument.AFTER, session=sessao)
            chave = contador["ultimo"]
        colecao.insert_one({"_id": chave, **campos}, session=sessao)
    return chave


def executar(banco, entidade, acao):
    colecao = banco[entidade]
    if acao == "listar":
        quantidade = 0
        for documento in colecao.find({}, {"senha": 0}).sort("_id", 1):
            pprint(documento, sort_dicts=False)
            quantidade += 1
        print(f"{quantidade} registro(s).")
        return
    chave = None
    if acao != "criar" or entidade in ("usuarios", "estudantes"):
        rotulo = {"usuarios": "CPF", "estudantes": "Matrícula"}.get(entidade, "ID")
        entrada = input(f"{rotulo}: ").strip()
        if entrada == "":
            raise ValueError("Informe a chave.")
        chave = CHAVES[entidade](entrada)
    campos = {}
    if acao == "excluir":
        if input(f"Excluir {entidade} com chave {chave}? [s/N] ").strip().lower() != "s":
            return
    else:
        print("Datas: AAAA-MM-DD. Listas: separe por vírgulas.")
        print("Enter mantém o campo; NULL limpa." if acao == "atualizar" else
              "Enter deixa o campo vazio. * indica obrigatório.")
        for campo, converter in CAMPOS[entidade].items():
            ler = getpass if campo == "senha" else input
            marca = "*" if campo in OBRIGATORIOS.get(entidade, ()) else ""
            valor = ler(f"{campo}{marca}: ")
            if acao == "atualizar" and valor == "":
                continue
            campos[campo] = None if valor in ("", "NULL") else converter(valor)
        if not campos:
            print("Nenhuma alteração solicitada.")
            return
    with banco.client.start_session() as sessao:
        resultado = sessao.with_transaction(lambda s: gravar(banco, s, entidade, acao, chave, campos))
    print(f"Operação concluída. Chave: {resultado}")


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    with MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=10000) as cliente:
        banco = cliente["universidade"]
        entidades = list(CAMPOS)
        acoes = ["criar", "listar", "atualizar", "excluir"]
        while True:
            print("\n1 Usuários | 2 Estudantes | 3 Cursos | 4 Vínculos | 0 Sair")
            escolha = input("Entidade: ").strip()
            if escolha == "0":
                return
            if escolha not in ("1", "2", "3", "4"):
                continue
            print("1 Criar | 2 Listar | 3 Atualizar | 4 Excluir | 0 Voltar")
            acao = input("Operação: ").strip()
            if acao in ("1", "2", "3", "4"):
                try:
                    executar(banco, entidades[int(escolha)-1], acoes[int(acao)-1])
                except DuplicateKeyError:
                    print("Chave ou valor único já cadastrado.")
                except ValueError as erro:
                    print(erro)
                except PyMongoError as erro:
                    print("Falha no MongoDB:", type(erro).__name__)


if __name__ == "__main__":
    main()
