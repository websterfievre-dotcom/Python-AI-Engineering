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
    if op2 == 0:
        raise ZeroDivisionError("Erro: divisão por zero")
    result = op1 / op2
    return result    
