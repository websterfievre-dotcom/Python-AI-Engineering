from util import *

def excluir_conta(contas):
    id = int(input("Entre com o id da conta: "))
    conta = pesquisar_conta(contas, id)
    if (not conta):
        print("Erro: conta não exite")
        exit()
    contas.remove(conta)

def consultar_contas(contas):
    for conta in contas:
        print(conta[0], conta[1], conta[2])

def consultar_conta(contas):
    id = int(input("Entre com o id da conta: "))
    conta = pesquisar_conta(contas, id)
    if conta: # if conta != []
        print(conta[0], conta[1], conta[2])
    else:
        print("Erro: conta não existe")