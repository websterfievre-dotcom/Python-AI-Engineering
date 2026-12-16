# pip install bs4
# pip install lxml
from urllib.request import urlopen
from bs4 import BeautifulSoup
import pandas as pd
from io import StringIO
from consultas import *

URL = "https://www.tiobe.com/tiobe-index/"

def acessar_url():
    try:
        html = urlopen(URL)
    except Exception as ex:
        print(ex)
        exit()
    return html

def exibir_cabecalho(bs):
    h1 = bs.find("h1")
    if h1:
        print(h1.text)
    else:
        print("Nenhum <h1> encontrado")

def obter_tabela(bs):
    tabela_html = bs.find("table", id="top20")
    if not tabela_html:
        print("Tabela não encontrada")
        exit()
    return tabela_html

def converter_tabela(tabela_html):
    df = pd.read_html(StringIO(str(tabela_html)))[0]
    return df

def limpar_df(df):
    df.drop("Change", axis=1, inplace=True)
    df.drop("Programming Language", axis=1, inplace=True)
    df.rename(columns={"Programming Language.1": "Language"}, inplace=True)
    df.rename(columns={"Change.1": "Change"}, inplace=True)
    df[["Ratings", "Change"]] = df[["Ratings", "Change"]].replace("%", "", regex=True).astype(float)
    return df

html = acessar_url()
bs = BeautifulSoup(html, "html.parser")
exibir_cabecalho(bs)
tabela_html = obter_tabela(bs)
df = converter_tabela(tabela_html)
#print(df)
limpar_df(df)
#print(df)
#consultar_numero_linguagens(df)
#consultar_linguagem_mais_usada(df)
#consultar_linguagem_menos_usada(df)
#consultar_linguagens_que_subiram(df)
cosultar_top5_que_mais_desceram(df)

