from menu import *
from util import *
from calcula import *
from constantes import *

calc = Calcula()
exibir_menu()
operacao = entrar_operacao()
while operacao != FIM:
    op1 = entrar_operando("Entre com primeiro operando: ")
    op2 = entrar_operando("Entre com segundo operando: ")
    match (operacao):
        case 1:
            result = calc.somar(op1, op2)
            print("Soma =", result)
        case 2:
            result = calc.subtrair(op1, op2)
            print("Subtração =", result)
        case 3:
            result = calc.multiplicar(op1, op2)
            print("Multiplicação =", result)
        case 4:
            try:
                result = calc.dividir(op1, op2)
                print("Divisão =", result)
            except ZeroDivisionError:
                print("Erro: divisão por zero")
        case _:
            print("Erro: operação inválida")
    exibir_menu()
    operacao = entrar_operacao()