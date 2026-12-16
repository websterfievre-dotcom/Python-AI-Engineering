class Calcula():

    def __init__(self, op1=None, op2=None):
        self.op1 = op1
        self.op2 = op2
        
    def somar(self, op1=None, op2=None):
        a = op1 if op1 is not None else self.op1
        b = op2 if op2 is not None else self.op2
        return a + b

    def subtrair(self, op1=None, op2=None):
        a = op1 if op1 is not None else self.op1
        b = op2 if op2 is not None else self.op2
        return a - b

    def multiplicar(self, op1=None, op2=None):
        a = op1 if op1 is not None else self.op1
        b = op2 if op2 is not None else self.op2
        return a * b

    def dividir(self, op1=None, op2=None):
        a = op1 if op1 is not None else self.op1
        b = op2 if op2 is not None else self.op2
        if b == 0:
            raise ZeroDivisionError("Erro: divisão por zero")
        return a / b
    
    def __str__(self):
        return f"{self.op1} {self.op2}"

'''
calc = Calcula(3, 2)
print(calc.somar())
print(calc.somar(5, 2))

print(calc.dividir(3, 2))

try:
    print(calc.dividir(3, 0))
except ZeroDivisionError:
    print("Erro: divisão por zero")
'''