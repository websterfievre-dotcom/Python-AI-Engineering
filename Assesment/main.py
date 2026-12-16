from pathlib import Path
from produtos import carregar_produtos, salvar_produtos
from atendimento import atender_cliente
from relatorios import exibir_fechamento

def main():
    caminho = Path(__file__).resolve().parent / "produtos.csv"
    produtos = carregar_produtos(caminho)
    clientes = []
    print("Caixa aberto.")
    while True:
        print("\n1 - Iniciar atendimento\n2 - Fechar caixa")
        opcao = input("Opção: ")
        if opcao == "1":
            clientes.append(atender_cliente(produtos, len(clientes) + 1))
        elif opcao == "2":
            exibir_fechamento(clientes, produtos)
            salvar_produtos(caminho, produtos)
            print("Estoque atualizado. Caixa fechado.")
            break
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()
