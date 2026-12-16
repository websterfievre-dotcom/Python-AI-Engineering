from conexao import *
from models import Conta

def incluir_conta_db(conta):
    try:
        sessionn = conectar()
        sessionn.add(conta)
        sessionn.commit()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(sessionn)

def alterar_conta_db(conta):
    try:
        session = conectar()
        session.query(Conta).filter(Conta.id == conta.id).update({"nome": conta.nome, "saldo": conta.saldo})
        session.commit()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(session)

def excluir_conta_db(conta):
    try:
        session = conectar()
        session.delete(conta)
        session.commit()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(session)

def consultar_conta_db(id):
    conta = None
    try:
        session = conectar()
        conta = session.query(Conta).get(id)
    except Exception as ex:
        print(ex)
    finally:
        desconectar(session)
    return conta 

def consultar_contas_db():
    contas = []
    try:
        session = conectar()
        contas = session.query(Conta).all()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(session)
    return contas