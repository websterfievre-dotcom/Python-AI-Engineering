autenticacao = {"usuario1": "demo1", "usuario2": "demo2", "usuario3": "demo3"}

#print(type(autenticacao))
#print(autenticacao)

usuario = input("Entre com o usuário: ")
if (usuario in autenticacao):
    senha = input("Entre com a senha: ")
    if autenticacao[usuario] == senha:
        print("Usuário logado")
    else:
        print("Erro: senha inválida")
else:
    print("Erro: usuário não cadastrado")