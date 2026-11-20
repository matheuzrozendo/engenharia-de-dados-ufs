import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

# Carrega as credenciais do arquivo .env
load_dotenv(Path(__file__).with_name(".env"))

uri = os.getenv("MONGO_URI")

if not uri:
    print("ERRO: MONGO_URI não encontrada no arquivo .env.")
else:
    cliente = None

    try:
        cliente = MongoClient(uri, serverSelectionTimeoutMS=10000)

        # Verifica a comunicação com o MongoDB Atlas
        cliente.admin.command("ping")

        print("Conexão com o MongoDB Atlas realizada com sucesso!")

    except Exception as erro:
        print("Falha na conexão:", type(erro).__name__)
        print("Verifique a senha, o endereço e o acesso de rede.")

    finally:
        if cliente is not None:
            cliente.close()
