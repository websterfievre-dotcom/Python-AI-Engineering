from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Conta(Base):
    __tablename__ = "contas"

    id = Column(Integer, primary_key=True)
    nome = Column(String)
    saldo = Column(Float)

    def __init__(self, nome, saldo):
        self.nome = nome
        self.saldo = saldo

    def json(self):
        return {"id": self.id, "nome": self.nome, "saldo": self.saldo}