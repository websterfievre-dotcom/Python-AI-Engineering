# Set é uma coleção de valores que não se repetem e não tem ordenação

def exibir(conjunto):
    for elem in conjunto:
        print(elem, end=" ")
    print()

print("Criar uma lista")
c1 = []
print(type(c1))
print()

print("Criar uma tupla")
c1 = ()
print(type(c1))
print()

print("Criar um dicionário")
c1 = {}
print(type(c1))
print()

print("Criar um conjunto")
c1 = set()
print(type(c1))
print()

print("Criação de um conjunto")
c1 = {4, 2, 2, 1, 1, 1, 3, 3, 5, 5}
exibir(c1)
print()

print("Insirir um dado no conjunto")
c1.add(1)
exibir(c1)
print()

print("Excluir o elemento 5")
if (5 in c1):
    c1.remove(5)
    exibir(c1)
else:
    print("Erro: elemento não existe")