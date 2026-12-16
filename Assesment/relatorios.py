from datetime import datetime

def calcular_total(itens):
    total = 0
    for item in itens:
        total += item[4]
    return total

def exibir_nota(cliente, itens):
    print(f"\n{cliente}")
    print("Data:", datetime.now().strftime("%d/%m/%Y %H:%M"))
    print(f"{'Item':>4} {'Produto':<20} {'Quant.':>6} {'Preço':>10} {'Total':>10}")
    print("-" * 55)
    for item in itens:
        print(f"{item[0]:>4} {item[1]:<20} {item[2]:>6} {item[3]:>10.2f} {item[4]:>10.2f}")
    print("Itens:", len(itens))
    print(f"Total: R$ {calcular_total(itens):.2f}")

def exibir_fechamento(clientes, produtos):
    print("\nClientes atendidos:")
    total_vendas = 0
    for cliente in clientes:
        print(f"{cliente[0]}: R$ {cliente[1]:.2f}")
        total_vendas += cliente[1]
    print(f"Total de vendas: R$ {total_vendas:.2f}")
    print("\nProdutos sem estoque:")
    for produto in produtos:
        if produto[2] == 0:
            print(produto[1])
