# pip install bs4
# pip install lxml

from urllib.request import urlopen, Request
from bs4 import BeautifulSoup
import pandas as pd
from io import StringIO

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
    df = df.rename(columns = {"Alfabetização (2016)": "Alfabetização"})
    return df

def limpar_df(df):
    df.drop("Bandeira", axis=1, inplace=True)
    df = df.replace("\xa0", "", regex=True).replace(",", ".", regex=True).replace("%", "", regex=True)
    df[["Área (km²)", "Alfabetização"]] = df[["Área (km²)", "Alfabetização"]].astype(float)
    df[["População", "PIB"]] = df[["População", "PIB"]].astype(int)
    return df

response = acessar_url()
bs = BeautifulSoup(response, "html.parser")
exibir_titulo(bs)
tabela = obter_tabela(bs)
df = converter_tabela(tabela)
print(list(df.columns))
df = alterar_nomes_colunas(df)
df = limpar_df(df)
#print(df[["UF", "Área (km²)", "População", "PIB", "Alfabetização"]].to_string(index=False))
#print(df.dtypes)

print("\nMaior estado:")
df_temp = df[df["Área (km²)"] == df["Área (km²)"].max()]
print(df_temp[["UF", "Área (km²)"]].to_string(index=False))