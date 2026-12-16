from produtos import buscar_produto, exibir_produtos
from relatorios import exibir_nota, calcular_total

def ler_inteiro(mensagem):
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("Erro: informe um número inteiro.")

def adicionar_item(produtos, itens):
    exibir_produtos(produtos)
    codigo = ler_inteiro("ID do produto: ")
    produto = buscar_produto(produtos, codigo)
    if produto is None:
        print("Erro: produto não cadastrado")
        return
    quantidade = ler_inteiro("Quantidade: ")
    if quantidade <= 0:
        print("Erro: quantidade deve ser maior que zero")
        return
    preco = produto[3]
    itens.append([len(itens) + 1, produto[1], quantidade, preco, preco * quantidade])
    produto[2] -= quantidade
    print("Item adicionado.")

def atender_cliente(produtos, numero):
    cliente = f"Cliente {numero}"
    itens = []
    while True:
        print(f"\n{cliente}\n1 - Adicionar item\n2 - Finalizar atendimento")
        opcao = input("Opção: ")
        if opcao == "1":
            adicionar_item(produtos, itens)
        elif opcao == "2":
            exibir_nota(cliente, itens)
            return [cliente, calcular_total(itens)]
        else:
            print("Opção inválida.")
