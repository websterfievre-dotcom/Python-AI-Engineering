# Calcular a média dos alunos e exibir os alunos aprovados (média >= 6) ou em 
# prova final (média < 6)
from tabulate import tabulate

APROVACAO = 6

turma = [["Gustavo", 6, 7], ["Gui", 6, 7], ["LP", 5, 6], ["Bill", 4, 7], ["João", 7, 6]]

def entrar_alunos():
    turma = []
    nome = input("Entre com o nome do aluno: ")
    while (nome != ""):
        nota1 = float(input("Entre com a nota 1: "))
        nota2 = float(input("Entre com a nota 2: "))
        turma.append([nome, nota1, nota2])
        nome = input("Entre com o nome do aluno: ")
    return turma

def exibir_aluno(aluno):
    print(aluno[0], aluno[1], aluno[2])

def calcular_media(nota1, nota2):
    media = (nota1 + nota2) / 2
    return media

def verifica_aprovacao(media):
    if (media >= APROVACAO):
        return "Aluno aprovado"
    else:
        return "Aluno em prova final"

def exibir_aprovacao(turma):
    turma.insert(0, ["Nome", "Média", "Status"])
    print(tabulate(turma, tablefmt="fancy_grid"))

# turma = entrar_alunos()
turma_aprovacao = []
for aluno in turma:
    media = calcular_media(aluno[1], aluno[2])
    status = verifica_aprovacao(media)
    turma_aprovacao.append([aluno[0], media, status])
exibir_aprovacao(turma_aprovacao)


