def pesquisar_conta(contas, id):
    conta_procurada = []
    for conta in contas:
        if (conta[0] == id):
            conta_procurada = conta
            break
    return conta_procurada

def entrar_inteiro():
    while True:
        try:
            num = int(input("Entre com o id: "))
            break # se não houver erro
        except Exception:
            print("Erro: valor inválido")
    return num