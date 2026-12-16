nome = "Ana Beatriz"

print("Exibir o nome caracter a caracter, sendo que cada caracter está em uma linha")
for car in nome:
    print(car)
print()
print("Exibir o nome na mesma linha")
for car in nome:
    print(car, end=" ")
print()
print("Exibir o nome com um espaço em braco entre cada caracter")
for car in nome:
    print(car, end="")