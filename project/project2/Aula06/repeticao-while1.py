# for vs while
# Como sabemos o número de repetições é melhor utilizar o comando for

repeticoes = 10
print("Exibir os números entre 1 e 10")
for i in range(repeticoes):
    print(i, end=" ")
print()

print("Exibir os números entre 1 e 10")
i = 0
while (i < repeticoes):
    print(i, end= " ")
    i += 1 # i = i + 1
