from conexao import *
from models import Produto

def alterar_produto_db(produto):
    try:
        session = conectar()
        rowcount = session.query(Produto).filter(Produto.id == produto.id).update({"quantidade": produto.quantidade})
        if rowcount > 0:
            session.commit()
            return True
        else:
            return False
    except Exception as ex:
        print(ex)
    finally:
        desconectar(session)

def consultar_produto_db(id):
    try:
        session = conectar()
        produto = session.query(Produto).get(id)
    except Exception as ex:
        print(ex)
    finally:
        desconectar(session)
    return produto

def consultar_produtos_db():
    produtos = []
    try:
        session = conectar()
        produtos = session.query(Produto).all()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(session)
    return produtos

def consultar_produtos_sem_estoque_db():
    #produtos = []
    try:
        session = conectar()
        produtos = session.query(Produto).filter(Produto.quantidade == 0).all()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(session)
    return produtos