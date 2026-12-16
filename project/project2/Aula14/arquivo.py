import os.path
from models import Conta
#ARQ = "C:\\Users\\lpmaia\\Desktop\\Python\\Turma-Python-N\\Aula13\\contas.csv"
#ARQ = r"C:\Users\lpmaia\Desktop\Python\Turma-Python-N\Aula13\contas.csv"

ARQ = "contas.csv"
DIR = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(DIR, ARQ)

def ler_contas():
    contas = []
    try:
        with open(ARQ, mode="r", encoding="UTF-8") as arq:
            for linha in arq:
                campos = linha.split(",")
                id, nome, saldo = int(campos[0]), campos[1], float(campos[2])
                contas.append(Conta(id, nome, saldo))
    except Exception as ex:
        print(ex)
    return contas

def gravar_contas(contas):
    try:
        with open(ARQ, mode="w", encoding="UTF-8") as arq:
            for conta in contas:
                arq.write(f"{conta.id},{conta.nome},{conta.saldo}\n")
    except Exception as ex:
        print(ex)