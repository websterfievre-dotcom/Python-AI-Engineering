from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os.path

BANCO = "banco.db"
DIR = os.path.dirname(__file__)
BANCO = os.path.join(DIR, BANCO)

engine = create_engine("sqlite:///" + BANCO)
Session = sessionmaker(bind=engine)
session = Session()

def conectar():
    return session

def desconectar(session):
    session.remove()