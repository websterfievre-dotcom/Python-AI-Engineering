# Faça um programa que leia um nome e duas notas (reias). As notas devem ser maiores ou iguais a zero e
# menores ou iguais a 10.
# Calcule a média das notas, caso estejam corretas, e exiba se o aluno foi aprovado (media >= 6) ou
# aluno em prova final (media < 6)

student_name = input("Digite o nome do aluno:")
grade_1 = float(input("Digite a primeira nota:"))
grade_2 = float(input("Digite a segunda nota:"))
if ((grade_1 < 0) or (grade_2 < 0) or (grade_1 > 10) or (grade_2 > 10)):
    print("As notas devem estar entre 0 e 10")
else:
    average = ((grade_1 + grade_2) / 2)
    if (average >= 6):
        print(f"{student_name} foi aprovado com média {average}")
    else:
        print(f"{student_name} foi reprovado com média {average}")