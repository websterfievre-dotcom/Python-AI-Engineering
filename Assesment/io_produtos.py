# (2) abrir o caixa lendo produtos.csv em LISTAS
# (3)(14) gravar de volta o CSV com alterações no fechamento

import csv
import os

def carregar_produtos(caminho_csv):
    """Retorna lista de produtos: [id:int, nome:str, estoque:int, preco:float]."""
    produtos = []
    if not os.path.exists(caminho_csv):
        print(f"ERRO: Arquivo '{caminho_csv}' não encontrado.")
        return produtos
    with open(caminho_csv, "r", encoding="utf-8", newline="") as f:
        leitor = csv.reader(f, delimiter=",")
        for linha in leitor:
            if not linha:
                continue
            pid = int(linha[0].strip())
            nome = linha[1].strip()
            qtd = int(linha[2].strip())
            preco = float(linha[3].strip())
            produtos.append([pid, nome, qtd, preco])
    return produtos

def salvar_produtos(produtos, caminho_csv):
    """Sobrescreve o CSV com [id, nome, estoque, preco]."""
    with open(caminho_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=",")
        for p in produtos:
            w.writerow([int(p[0]), str(p[1]), int(p[2]), float(p[3])])
