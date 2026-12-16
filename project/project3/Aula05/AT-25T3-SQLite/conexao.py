import sqlite3, os.path

BANCO = "mercado.db"
DIR = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(DIR, BANCO)

def conectar():
    conn = None
    try:
        conn = sqlite3.connect(BANCO)
    except:
        print("Erro: conexão com o banco")
        exit()
    return conn

def desconectar(conn):
    if conn:
        conn.close()