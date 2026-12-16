
repeticoes = 10
print("Exibe os números entre 0 e 9 na mesma linha")
for i in range(repeticoes):
    print(i, end=" ")
print()
print("Exibe os números entre 1 e 9")
for i in range(1, repeticoes):
    print(i, end=" ")
print()
print("Exibe apenas os números a partir de 5 até 9")
for i in range(5, repeticoes):
    print(i, end=" ")
print()
print("Exibe os números ímpares entre 1 e 9")
for i in range(1, repeticoes, 2):
    print(i, end=" ")
print()
print("Exibe os números pares entre 10 e 2, de forma descrescente")
for i in range(repeticoes, 0, -2):
    print(i, end=" ")


