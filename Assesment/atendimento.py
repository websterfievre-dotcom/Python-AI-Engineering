# (4) vários clientes: iniciar/finalizar atendimento
# (5) identificação "Cliente #"
# (6)(7)(8)(9)(10) inclusão de itens, validação, total e baixa no estoque

def _encontra_produto_por_id(produtos, pid):
    for i in range(len(produtos)):
        if int(produtos[i][0]) == pid:
            return i
    return -1

def iniciar_atendimento(produtos, cliente_num, input_fn=input):
    """
    Retorna (itens, total, produtos_atualizados).
    itens: [[ordem, nome, quant, preco_unit, total_item], ...]
    total: float
    """
    itens = []
    ordem = 1
    total = 0.0
    while True:
        print("\n[Enter] continua | 'F' finaliza cliente")
        op = input_fn("Opção: ").strip().upper()
        if op == "F":
            break

        # (8) id do produto deve existir
        try:
            pid = int(input_fn("Id do produto: ").strip())
        except ValueError:
            print("Erro: produto não cadastrado.")
            continue

        idx = _encontra_produto_por_id(produtos, pid)
        if idx == -1:
            print("Erro: produto não cadastrado.")
            continue

        # (9) quantidade > 0
        try:
            quant = int(input_fn("Quantidade: ").strip())
        except ValueError:
            print("Erro: quantidade deve ser maior que zero.")
            continue
        if quant <= 0:
            print("Erro: quantidade deve ser maior que zero.")
            continue

        nome = produtos[idx][1]
        preco = float(produtos[idx][3])

        # (10) dar baixa no estoque (não validar disponível, conforme enunciado)
        produtos[idx][2] = int(produtos[idx][2]) - quant

        tot_item = preco * quant
        itens.append([ordem, nome, quant, preco, tot_item])
        total += tot_item
        ordem += 1

    return itens, total, produtos
