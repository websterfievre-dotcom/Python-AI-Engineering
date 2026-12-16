from conexao import *
from models import Conta

def consultar_contas_db():
    session = conectar()
    try:
        contas = session.query(Conta).all()
        return contas
    except Exception as ex:
        print(ex)
    finally:
        session.close()

def consultar_conta_db(id):
    session = conectar()
    try:
        conta = session.get(Conta, id)
        return conta
    except Exception as ex:
        print(ex)
    finally:
        session.close()        

def criar_conta_db(conta):
    session = conectar()
    try:
        session.add(conta)
        session.commit()
    except Exception as ex:
        print(ex)
    finally:
        session.close()        

def atualizar_conta_db(id, dados):
    session = conectar()
    try:
        conta = session.get(Conta, id)
        if not conta:
            return None
        conta.nome = dados["nome"]
        conta.saldo = float(dados["saldo"])
        session.commit()
        return conta
    except Exception as ex:
        print(ex)
    finally:
        session.close()    

def excluir_conta_db(id):
    session = conectar()
    try:
        conta = session.get(Conta, id)
        if not conta:
            return False
        session.delete(conta)
        session.commit()
        return True
    except Exception as ex:
        print(ex)
    finally:
        session.close()        

