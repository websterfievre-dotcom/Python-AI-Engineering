# (12) fechamento: lista de clientes e total de vendas
# (13) listar produtos sem estoque
# (14) a gravação atualizada do CSV é feita via io_produtos.salvar_produtos(...)
# (15)(16) discussão de múltiplos caixas (funções retornam texto explicativo)

from datetime import datetime

def imprimir_fechamento(vendas):
    """
    vendas: lista de listas [cliente_num:int, total:float]
    """
    print("\nFechamento do caixa")
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    print(f"Data: {agora}\n")
    print(f"{'Cliente':<10} {'Total':>6}")
    print(f"{'-'*10} {'-'*6}")
    soma = 0.0
    for v in vendas:
        soma += v[1]
        total_fmt = int(v[1]) if float(v[1]).is_integer() else v[1]
        print(f"Cliente {v[0]:<2} {total_fmt:>9}")
    soma_fmt = int(soma) if soma.is_integer() else soma
    print(f"\nTotal de vendas: {soma_fmt}")

def listar_sem_estoque(produtos):
    """Imprime produtos com estoque == 0."""
    sem = [p for p in produtos if int(p[2]) == 0]
    if not sem:
        return
    print("\nProdutos sem estoque:")
    for p in sem:
        print(p[1])

def problema_multiplos_caixas():
    # (15) Comentário do enunciado
    # Problema: condição de corrida no estoque/arquivo.
    return ("(15) Com mais de um caixa, ocorreriam 'condições de corrida': "
            "dois caixas poderiam vender simultaneamente o mesmo item sem sincronização, "
            "gerando estoque incorreto e gravações conflitantes no produtos.csv.")

def solucao_multiplos_caixas():
    # (16) Comentário do enunciado
    # Solução dentro do conteúdo do bloco (arquivos): travas/centralização.
    return ("(16) Uma solução é centralizar a atualização com TRAVA DE ARQUIVO "
            "(ex: file locking) ou usar um 'servidor' único que processe as vendas, "
            "aplicando as baixas de forma sequencial/atômica. Em cursos, outra opção é "
            "usar um banco de dados com transações para evitar concorrência.")
