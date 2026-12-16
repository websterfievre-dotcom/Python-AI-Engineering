# Calcular a média dos alunos e exibir os alunos aprovados (média >= 6) ou em 
# prova final (média < 6)
turma = [["Gustavo", 6, 7], ["Gui", 6, 7], ["LP", 5, 6], ["Bill", 4, 7], ["João", 7, 6]]

for aluno in turma:
    print(aluno[0], aluno[1], aluno[2])
    media = (aluno[1] + aluno[2]) / 2
    print(media)
    if (media >= 6):
        print("Aluno aprovado")
    else:
        print("Aluno em prova final")

