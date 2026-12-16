from menu import *
from util import *
from calcula import *
from constantes import *

exibir_menu()
operacao = entrar_operacao()
while operacao != FIM:
    op1 = entrar_operando("Entre com primeiro operando: ")
    op2 = entrar_operando("Entre com segundo operando: ")
    match (operacao):
        case 1:
            result = somar(op1, op2)
            print("Soma =", result)
        case 2:
            result = subtrair(op1, op2)
            print("Subtração =", result)
        case 3:
            result = multiplicar(op1, op2)
            print("Multiplicação =", result)
        case 4:
            if (op2 != 0):
                result = dividir(op1, op2)
                print("Divisão =", result)
            else:
                print("Erro: divisão por zero")
        case _:
            print("Erro: operação inválida")
    exibir_menu()
    operacao = entrar_operacao()