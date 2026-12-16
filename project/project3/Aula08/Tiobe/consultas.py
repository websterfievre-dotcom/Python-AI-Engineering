def obter_mes_ano_atual_anterior(df):
    colunas = list(df.columns)
    mes_nao_atual = colunas[0]
    mes_ano_anterior = colunas[1]
    return mes_nao_atual, mes_ano_anterior

def consultar_numero_linguagens(df):
    print("\nNúmero de linguagens:", len(df))

def consultar_linguagem_mais_usada(df):
    print("\nLinguagem mais usada:")
    print(df[df["Ratings"] == df["Ratings"].max()].to_string(index=False))

def consultar_linguagem_menos_usada(df):
    print("\nLinguagem menos usada:")
    print(df[df["Ratings"] == df["Ratings"].min()].to_string(index=False))

def consultar_linguagens_que_subiram(df):
    mes_nao_atual, mes_ano_anterior = obter_mes_ano_atual_anterior(df)
    print("\nLinguagens que subiram")
    df_subiram = df[df[mes_nao_atual] < df[mes_ano_anterior]]
    print(df_subiram.to_string(index=False))

def cosultar_top5_que_mais_desceram(df_original):
    mes_nao_atual, mes_ano_anterior = obter_mes_ano_atual_anterior(df_original)
    print("\nLinguagens que mais desceram")
    df = df_original.copy()
    df["Diferença"] = (df[mes_nao_atual] - df[mes_ano_anterior])
    df = df.sort_values(by=["Diferença"], ascending=False).head(5)
    print(df[["Language", "Diferença"]].to_string(index=False))