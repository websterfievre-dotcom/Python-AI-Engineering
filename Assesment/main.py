# (1)(2)(3)(4)(5)(11)(12)(13)(14) Orquestra tudo

from io_produtos import carregar_produtos, salvar_produtos
from atendimento import iniciar_atendimento
from recibo import imprimir_nota
from relatorio import imprimir_fechamento, listar_sem_estoque, problema_multiplos_caixas, solucao_multiplos_caixas

CSV = "produtos.csv"

def main(input_fn=input):
    # (2) abrir caixa e ler CSV
    produtos = carregar_produtos(CSV)
    if not produtos:
        return

    vendas = []  # (12) lista de [cliente_num, total]
    cliente_num = 1

    while True:
        print("\n=== MENU ===")
        print("1 - Iniciar atendimento")
        print("2 - Fechar caixa")
        op = input_fn("Escolha: ").strip()

        if op == "1":
            # (4)(5) atender cliente e no final emitir nota (11)
            itens, total, produtos = iniciar_atendimento(produtos, cliente_num, input_fn)
            imprimir_nota(cliente_num, itens, total)
            vendas.append([cliente_num, total])
            cliente_num += 1

        elif op == "2":
            # (12) fechamento do caixa
            imprimir_fechamento(vendas)
            # (13) listar sem estoque
            listar_sem_estoque(produtos)
            # (3)(14) salvar CSV atualizado
            salvar_produtos(produtos, CSV)
            # (15)(16) comentários explicativos
            print("\n" + problema_multiplos_caixas())
            print(solucao_multiplos_caixas())
            break
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()
