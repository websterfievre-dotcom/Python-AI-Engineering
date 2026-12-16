import os.path
from constantes import *
from models import Produto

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
                produtos.append(Produto(id, nome, quantidade, preco))
    except Exception as ex:
        print(ex)
    return produtos

def gravar_produtos(produtos):
    try:
        with open(ARQ, mode="w", encoding="UTF-8") as arquivo:
            for produto in produtos:
                arquivo.write(produto.retornar_csv())
    except Exception as ex:
        print(ex)