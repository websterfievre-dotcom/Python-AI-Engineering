# Lê dois arquivos excel com notas de alunos, contatena e gera um novo arquivo de aprovação
import os.path, glob
import pandas as pd

APROVACAO = 6

def definir_arquivo(arq):
    dir = os.path.dirname(__file__)
    arq = os.path.join(dir, arq)
    return arq

def ler_arquivos(arqs):
    df_turma = pd.DataFrame()
    try:
        for arq in glob.glob(arqs):
            df = pd.read_excel(arq)
            df_turma = pd.concat([df_turma, df], axis=0, ignore_index=True)
    except:
        print("Erro: leitura do arquivo")
        exit()
    return df_turma

def calcular_media(aluno):
    return round((aluno["nota1"] + aluno["nota2"]) / 2, 1)

def verificar_aprovacao(df_turma):
    df_aprovacao = pd.DataFrame(columns=["Nome", "Média", "Status"])
    for _, aluno in df_turma.iterrows():
        media = calcular_media(aluno)
        if media >= APROVACAO:
            # Incluir na última posição do dataframe df_aprovacao
            df_aprovacao.loc[len(df_aprovacao)] = [aluno["nome"], media, "Aprovado"]
        else:
            df_aprovacao.loc[len(df_aprovacao)] = [aluno["nome"], media, "Prova final"]
    return df_aprovacao

def gravar_arquivo(arq, df_turma, df_aprovacao):
    try:
        with pd.ExcelWriter(arq) as writer:
            df_turma.to_excel(writer, sheet_name="notas", index=False)
            df_aprovacao.to_excel(writer, sheet_name="aprovacao", index=False)
            print("Arquivo gravado")
    except:
        print("Erro: gravação do arquivo")

arqs = definir_arquivo("turma*.xlsx")
df_turma = ler_arquivos(arqs)
#print(df_turma)
df_aprovacao = verificar_aprovacao(df_turma)
#print(df_aprovacao)
arq_saida = definir_arquivo("aprovacao.xlsx")
gravar_arquivo(arq_saida, df_turma, df_aprovacao)