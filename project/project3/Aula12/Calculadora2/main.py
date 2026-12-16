FIM = 0

def exibir_menu():
    print("----Menu----")
    print("[1] - Somar")
    print("[2] - Subtrair")
    print("[3] - Multiplicar")
    print("[4] - Dividir")
    print("[0] - Sair")

def entrar_operacao():
    operacao = int(input("Entre com a operação: "))
    return operacao

def entrar_operando(msg):
    op = float(input(msg))
    return op

def somar(op1, op2):
    result = op1 + op2
    return result

def subtrair(op1, op2):
    result = op1 - op2
    return result

def multiplicar(op1, op2):
    result = op1 * op2
    return result

def dividir(op1, op2):
    result = op1 / op2
    return result    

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