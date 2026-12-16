# pip install bs4
# pip install lxml

from urllib.request import urlopen, Request
from bs4 import BeautifulSoup
import pandas as pd
from io import StringIO
from consultas import *

URL = "https://pt.wikipedia.org/wiki/Unidades_federativas_do_Brasil"

def acessar_url():
    try:
        request = Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        response = urlopen(request)
    except Exception as ex:
        print(ex)
        exit()
    return response

def exibir_titulo(bs):
    titulo = bs.title.text
    if not titulo:
        print("Erro: título não existe")
        return
    print(titulo)

def obter_tabela(bs):
    tabela = bs.find("table", {"class": "wikitable"})
    if not tabela:
        print("Erro: tabela não encontrada")
        exit()
    return tabela

def converter_tabela(tabela):
    df = pd.read_html(StringIO(str(tabela)))[0]
    return df

def alterar_nomes_colunas(df):
    df = df.rename(columns = {"Unidade federativa": "UF"})
    df = df.rename(columns = {"População (Censo 2022)": "População"})
    df = df.rename(columns = {"PIB (2015)": "PIB"})
    df = df.rename(columns = {"IDH (2010)": "IDH"})
    df = df.rename(columns = {"Alfabetização (2016)": "Alfabetização"})
    df = df.rename(columns = {"Mortalidade infantil (2016)": "Mortalidade infantil"})
    df = df.rename(columns = {"Expectativa de vida (2016)": "Expectativa de vida"})
    return df

def limpar_df(df):
    df.drop("Bandeira", axis=1, inplace=True)
    df = df.replace("\xa0", "", regex=True) \
            .replace(",", ".", regex=True) \
            .replace("%", "", regex=True) \
            .replace("‰", "", regex=True) \
            .replace(" anos", "", regex=True)
    df["IDH"] = df["IDH"] / 1000
    df[["Área (km²)", "IDH", "Alfabetização", "Mortalidade infantil", "Expectativa de vida"]] = (
        df[["Área (km²)", "IDH", "Alfabetização", "Mortalidade infantil", "Expectativa de vida"]].astype(float)
    )
    df[["População", "PIB"]] = df[["População", "PIB"]].astype(int)
    return df

def exibir_df(df):
    #print(list(df.columns))
    colunas = ["UF", "Área (km²)", "População", "PIB", "IDH", "Alfabetização", 
               "Mortalidade infantil", "Expectativa de vida"]
    print(df[colunas].to_string(index=False))
    print(df.dtypes)

response = acessar_url()
bs = BeautifulSoup(response, "html.parser")
exibir_titulo(bs)
tabela = obter_tabela(bs)
df = converter_tabela(tabela)
df = alterar_nomes_colunas(df)
df = limpar_df(df)
exibir_df(df)

consultar_maior_menor_estado(df)
consultar_top5_PIB(df)

import matplotlib.pyplot as plt
df_top5_PIB = df.nlargest(5, "PIB")
df_top5_PIB.plot.bar(x = "Abreviação", y = "PIB")
plt.title("Top 5 PIBs")
plt.xlabel("")
plt.ylabel("PIB")
plt.show()
