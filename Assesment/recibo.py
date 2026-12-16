# (11) impressão da "nota fiscal" do cliente, sem bibliotecas externas

from datetime import datetime

def _linha():
    return "-" * 48

def imprimir_nota(cliente_num, itens, total, dt=None):
    """
    itens: lista de listas [ordem:int, nome:str, quant:int, preco_unit:float, total_item:float]
    total: float
    """
    if dt is None:
        dt = datetime.now()
    print(f"\nCliente {cliente_num}")
    print(f"Data: {dt.strftime('%d/%m/%Y %H:%M')}\n")
    print(f"{'Item':>4}  {'Produto':<10}  {'Quant.':>5}  {'Preço':>6}  {'Total':>6}")
    print(_linha())
    for it in itens:
        print(f"{it[0]:>4}  {it[1]:<10}  {it[2]:>5}  {it[3]:>6.0f}  {it[4]:>6.0f}")
    print(f"\nItens: {len(itens)}")
    print(f"Total: {int(total) if total.is_integer() else total}")
