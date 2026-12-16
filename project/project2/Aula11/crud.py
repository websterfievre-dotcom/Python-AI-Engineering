from util import *
from tabulate import tabulate

def alterar_conta(contas):
    id = entrar_inteiro()
    conta = pesquisar_conta(contas, id)
    if (not conta):
        print("Erro: conta não exite")
        return
    nome = input("Entre com o nome: ")
    oper = input("Entre com [C]rédito ou [D]ébito: ").upper()
    # TODO problema
    valor = float(input("Entre com o valor: "))
    if (oper == "C"):
        conta[2] += valor
    elif (oper == "D"):
        conta[2] -= valor
    else:
        print("Erro: operação inválida")

def incluir_conta(contas):
    id = entrar_inteiro()
    conta = pesquisar_conta(contas, id)
    if conta:
        print("Erro: conta já existe")
        return
    # TODO problema
    nome = entrar_nome()
    saldo = entrar_saldo()
    contas.append([id, nome, saldo])

def excluir_conta(contas):
    id = entrar_inteiro()
    conta = pesquisar_conta(contas, id)
    if (not conta):
        print("Erro: conta não exite")
        return
    contas.remove(conta)

def consultar_contas(contas):
    tabela = [["Id", "Nome", "Saldo"]]
    for conta in contas:
        tabela.append(conta)
    print(tabulate(tabela, headers="firstrow", tablefmt="fancy_grid"))

def consultar_conta(contas):
    id = entrar_inteiro()
    conta = pesquisar_conta(contas, id)
    if not conta:
        print("Erro: conta não existe")
        return
    tabela = [["Id", "Nome", "Saldo"]]
    tabela.append(conta)
    print(tabulate(tabela, headers="firstrow", tablefmt="fancy_grid"))
        