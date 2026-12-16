import os
import pandas as pd

APROVACAO = 6
NOTA1, NOTA2 = 0, 1

def definir_arquivo(arq):
    dir = os.path.dirname(__file__)
    arq = os.path.join(dir, arq)
    return arq

def ler_turma():
    df_turma = None
    try:
        df_turma = pd.read_json(arq, encoding="utf-8")
    except:
        print("Erro: leitura do arquivo")
        exit()
    return df_turma

def calcular_media(aluno):
    return round((aluno["notas"][NOTA1] + aluno["notas"][NOTA2]) / 2, 1)

def verificar_aprovacao(df_turma):
    df_aprovacao = pd.DataFrame(columns=["nome", "média", "status"])
    for _, aluno in df_turma.iterrows():
        media = calcular_media(aluno)
        if media >= APROVACAO:
            # Inserir na última posição do dataframe
            df_aprovacao.loc[len(df_aprovacao)] = [aluno["nome"], media, "Aprovado"]
        else:
            df_aprovacao.loc[len(df_aprovacao)] = [aluno["nome"], media, "Prova final"]
    return df_aprovacao

def gravar_arquivo(arq, df_aprovacao):
    try:
        df_aprovacao.to_json(arq, orient="records", indent=4, force_ascii=False)
    except:
        print("Erro: gravação do arquivo")        

arq = definir_arquivo("turma.json")
df_turma = ler_turma()
#print(df_turma)
df_aprovacao = verificar_aprovacao(df_turma)
#print(df_aprovacao)
arq = definir_arquivo("aprovacao.json")
gravar_arquivo(arq, df_aprovacao)