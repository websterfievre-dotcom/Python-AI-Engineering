# O programa deve ler um número inteiro e exibir se o número é par ou ímpar

numero = int(input("Digite um número: "))
if numero % 2 == 0:
    print("O número é par.")
else:
    print("O número é ímpar.")

# Com parêntesis
if ((numero % 2) == 0):
    print("O número é par.")
else:
    print("O número é ímpar.")
