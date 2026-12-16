# Calculadora versão 4

def exibir_menu():
    print("----Menu----")
    print("[1] - Somar")
    print("[2] - Subtrair")
    print("[3] - Multiplicar")
    print("[4] - Dividir")
    print("[0] - Sair")

def entrar_operacao():
    exibir_menu()
    operacao = int(input("Entre com a operação: "))
    while True: # do/while
        if (operacao < 0) or (operacao > 4):
            print("Erro: operação inválida")
        else:
            break
        operacao = int(input("Entre com a operação: "))
    return operacao

def entrar_operando(msg):
    op = float(input(msg))
    return op

def somar(op1, op2):
    result = op1 + op2
    print("Soma =", result)

def subtrair(op1, op2):
    result = op1 - op2
    print("Subtração =", result)

def multiplicar(op1, op2):
    result = op1 * op2
    print("Multiplicação =", result)

def dividir(op1, op2):
    if (op2 != 0):
        result = op1 / op2
        print("Divisão =", result)
    else:
        print("Erro: divisão por zero")

def realizar_operacao(oper, op1, op2):
    match (oper):
        case 1:
            somar(op1, op2)
        case 2:
            subtrair(op1, op2)
        case 3:
            multiplicar(op1, op2)
        case 4:
            dividir(op1, op2)
        case _:
            print("Erro: operação inválida")

operacao = entrar_operacao()
while (operacao != 0):
    op1 = entrar_operando("Entre com primeiro operando: ")
    op2 = entrar_operando("Entre com segundo operando: ")
    realizar_operacao(operacao, op1, op2)
    operacao = entrar_operacao()