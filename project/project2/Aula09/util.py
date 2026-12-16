def pesquisar_conta(contas, id):
    conta_procurada = []
    for conta in contas:
        if (conta[0] == id):
            conta_procurada = conta
            break
    return conta_procurada