# Calcular a média dos alunos e exibir os alunos aprovados (média >= 6) ou em 
# prova final (média < 6)
APROVACAO = 6

turma = [["Gustavo", 6, 7], ["Gui", 6, 7], ["LP", 5, 6], ["Bill", 4, 7], ["João", 7, 6]]

def exibir_aluno(aluno):
    print(aluno[0], aluno[1], aluno[2])

def calcular_media(nota1, nota2):
    media = (nota1 + nota2) / 2
    return media

def exibir_aprovacao(media):
    if (media >= APROVACAO):
        print("Aluno aprovado")
    else:
        print("Aluno em prova final")

for aluno in turma:
    exibir_aluno(aluno)
    media = calcular_media(aluno[1], aluno[2])
    print(media)
    exibir_aprovacao(media)


