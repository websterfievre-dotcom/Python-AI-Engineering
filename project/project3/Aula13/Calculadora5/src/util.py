from constantes import *

def entrar_inteiro(msg):
    while True:
        try:
            num = int(input(msg))
            break
        except ValueError:
            print("Erro: valor inválido")
    return num

def entrar_real(msg):
    while True:
        try:
            num = float(input(msg))
            break
        except ValueError:
            print("Erro: valor inválido")
    return num

def entrar_operacao():
    while True:
        operacao = entrar_inteiro("Entre com a operação: ")
        if operacao in OPCOES:
            break
        else:
            print("Erro: operação inválida")
    return operacao

def entrar_operando(msg):
    op = entrar_real("Entre com o operando: ")
    return op