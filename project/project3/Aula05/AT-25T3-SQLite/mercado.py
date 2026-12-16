from crud import consultar_produtos
from atendimento import *
from fechamento import *
from menus import *

abrir_caixa = menu_abrir_caixa()
if not abrir_caixa:
    exit()
consultar_produtos()
cliente, clientes = 0, []
opcao = menu_caixa()
while opcao != FECHAR_CAIXA:
    cliente, total_compra = atender_cliente(cliente)
    if total_compra > 0:
        clientes.append([cliente, total_compra])
    opcao = menu_caixa()
if clientes:
    fechar_caixa(clientes)
    exibir_produtos_sem_estoque()
else:
    print("Nenhum cliente atendido")