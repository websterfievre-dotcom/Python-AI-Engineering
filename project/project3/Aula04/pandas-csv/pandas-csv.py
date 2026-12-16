import pandas as pd
import os.path

APROVACAO = 6

def definir_arquivo(arq):
    dir = os.path.dirname(__file__)
    arq = os.path.join(dir, arq)
    return arq

def ler_arquivo(arq):
    df_turma = None
    try:
        df_turma = pd.read_csv(arq, sep=";", encoding="utf-8", header=None)
        df_turma.columns = ["nome", "nota 1", "nota 2"]
    except:
        print("Erro: leitura do csv")
        exit()
    return df_turma

def calcular_media(aluno):
    return round((aluno["nota 1"] + aluno["nota 2"]) / 2, 1)

def verificar_aprovacao(df_turma):
    df_aprovacao = pd.DataFrame(columns=["nome", "média", "status"])
    for _, aluno in df_turma.iterrows():
        media = calcular_media(aluno)
        if media >= APROVACAO:
            # Insirir a linha no final do dafaframe
            df_aprovacao.loc[len(df_aprovacao)] = [aluno["nome"], media, "Aprovado"]
        else:
            df_aprovacao.loc[len(df_aprovacao)] = [aluno["nome"], media, "Prova final"]
    return df_aprovacao

def gravar_arquivo(arq, df_aprovacao):
    try:
        df_aprovacao.to_csv(arq, sep=";", index=False)
    except:
        print("Erro: gravação do arquivo csv")

def limpar_df(df_turma):
    # Converter a vírgula para ponto nas colunas notas
    df_turma[["nota 1", "nota 2"]] = df_turma[["nota 1", "nota 2"]].replace(",", ".", regex=True)
    # Converter as colunas notas para números
    df_turma[["nota 1", "nota 2"]] = df_turma[["nota 1", "nota 2"]].apply(pd.to_numeric)
    
arq_entrada = definir_arquivo("turma.csv")
df_turma = ler_arquivo(arq_entrada)
#print(df_turma)
print(df_turma.dtypes)
limpar_df(df_turma)
#print(df_turma)
print(df_turma.dtypes)
df_aprovacao = verificar_aprovacao(df_turma)
print(df_aprovacao.to_string(index=False))
arq_saida = definir_arquivo("aprovacao.csv")
gravar_arquivo(arq_saida, df_aprovacao)

