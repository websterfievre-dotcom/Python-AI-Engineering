import os.path
from constantes import *

ARQ = "produtos.csv"
DIR = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(DIR, ARQ)

def ler_produtos():
    produtos = []
    try:
        with open(ARQ, mode="r", encoding="UTF-8") as arquivo:
            for linha in arquivo:
                campos = linha.split(",")
                id, nome, quantidade, preco = int(campos[ID_PRODUTO]), campos[NOME], int(campos[QUANTIDADE]), float(campos[PRECO])
                produtos.append({"id": id, "nome": nome, "quantidade": quantidade, "preco": preco})
    except Exception as ex:
        print(ex)
    return produtos

def gravar_produtos(produtos):
    try:
        with open(ARQ, mode="w", encoding="UTF-8") as arquivo:
            for produto in produtos:
                arquivo.write(f"{produto["id"]},{produto["nome"]},{produto["quantidade"]},{produto["preco"]}\n")
    except Exception as ex:
        print(ex)