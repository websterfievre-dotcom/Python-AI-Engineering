from crud_db import *
from utils import *

def consultar_produtos_sem_estoque():
    produtos = consultar_produtos_sem_estoque_db()
    if not produtos:
        print("Não há produtos sem estoque")
    return produtos

def alterar_produto(produto):
    alteracao_ok = alterar_produto_db(produto)
    if not alteracao_ok:
        print("Erro: na alteração do produto")
    
def consultar_produtos():
    produtos = consultar_produtos_db()
    if not produtos:
        print("Não há produtos no BD")
        exit()
    for produto in produtos:
        print(produto)

def consultar_produto():
    while True:
        id = entrar_id_produto()
        produto = consultar_produto_db(id)
        if produto:
            return produto
        else:
            print("Erro: produto não existe")
        