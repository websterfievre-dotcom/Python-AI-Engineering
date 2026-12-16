import os.path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BANCO = "mercado.db"
DIR = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(DIR, BANCO)

def conectar():
    try:
        engine = create_engine("sqlite:///" + BANCO)
        session = sessionmaker(bind=engine)()
    except Exception as ex:
        print(ex)
        exit()
    return session

def desconectar(session):
    if (session):
        session.close()
