lista = ["LP", 1, 3.14, True, [1,2,3]]
print(lista, end="\n\n")
print("Alterar um valor da lista, no caso, a posição 0")
lista[0] = "LP Maia"
print(lista, end="\n\n")
print("Incluir um valor na lista, no caso, Maria")
lista.append("Maria")
print(lista, end="\n\n")
print("Incluir em uma posição da lista, no caso, na posição 1")
lista.insert(1, "João")
print(lista, end="\n\n")
print("Excluir um elemento em uma posição específica, no caso, na posição 1")
del lista[1]
print(lista, end="\n\n")
print("Excluir um elemento da lista pelo valor, no caso, Maria")
lista.remove("Maria")
print(lista, end="\n\n")

print("Excluir o último elemento da lista")
lista.pop()
print(lista, end="\n\n")

print("Excluir o elemento na posição 1 da lista")
lista.pop(1)
print(lista, end="\n\n")

print("Verificar se um dado está na lista, no caso, 3.14")
print(3.14 in lista, end="\n\n")
print("Concatenação de duas listas")
lista = lista + ["João", "Maria"]
print(lista, end="\n\n")
print("Erro: acesso fora da lista")
print(lista[7])