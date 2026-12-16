# Somar os números digitados pelo usuário até que o número seja igual a zero (flag),
# e calcule a média dos números digitados
# Como não sabemos o número de repetições, devemos utilizar o comando while

cont = 0
soma = 0
num = int(input("Entre com um número: "))
while (num != 0):
    soma += num
    cont += 1
    num = int(input("Entre com um número: "))
if (cont > 0):
    print("Soma =", soma)
    media = soma / cont
    print("Média =", media)
else:
    print("Não há dados a serem processados")
          