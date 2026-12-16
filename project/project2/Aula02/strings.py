# Criação de string com aspas simple
nome = 'LP Maia'
print(nome)
# Criação de string com aspas dupla
nome = "LP Maia"
print(nome)

# Converte todos os caracteres em maiúsculos
nome = nome.upper()
print(nome)

# Converte todos os caracteres em minúsculos
nome = nome.lower()
print(nome)

# Converte os caracteres maiúculos em minúsculos e vice versa
nome = "LP Maia"
nome = nome.swapcase()
print(nome)

# Converte apenas o primeiro caractere da primeira palavra em maúsculo
nome = "luiz maia"
nome = nome.capitalize()
print(nome)

# Converte os primeiros caracteres de cada palavra em maúsculo
nome = "luiz maia"
nome = nome.title()

# Verifica se todos os caracteres são minúsculos
nome = "luiz maia"
print(nome.islower())

# Verifica se todos os caracteres são maiúsculos
nome = "LP"
print(nome.isupper())

# Divide a string em substrings
nome = "LP Maia"
nome_sobrenome = nome.split(" ")
print(nome_sobrenome[1].upper(), nome_sobrenome[0])
print(len(nome_sobrenome))
