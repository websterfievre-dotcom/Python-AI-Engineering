import csv

def carregar_produtos(caminho):
    produtos = []
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        for linha in csv.reader(arquivo):
            produtos.append([int(linha[0]), linha[1], int(linha[2]), float(linha[3])])
    return produtos

def salvar_produtos(caminho, produtos):
    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
        csv.writer(arquivo).writerows(produtos)

def buscar_produto(produtos, codigo):
    for produto in produtos:
        if produto[0] == codigo:
            return produto
    return None

def exibir_produtos(produtos):
    print("\nProdutos cadastrados:")
    for produto in produtos:
        print(f"{produto[0]} - {produto[1]} | Estoque: {produto[2]} | R$ {produto[3]:.2f}")
