from conexao import *
from models import Produto

def alterar_produto_db(produto):
    comando = "update produto set quantidade = ? where id = ?;"
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando, (produto.quantidade, produto.id))
        conn.commit()
        if cursor.rowcount > 0:
            return True
        else:
            return False
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)

def consultar_produto_db(id):
    comando = "select * from produto where id = ?;"
    produto = None
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando, (id,))
        registro = cursor.fetchone()
        if registro:
            id = int(registro[0])
            nome = registro[1]
            quantidade = int(registro[2])
            preco = float(registro[3])
            produto = Produto(id, nome, quantidade, preco)
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)
    return produto

def consultar_produtos_db():
    comando = "select * from produto;"
    produtos = []
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando)
        registros = cursor.fetchall()
        for registro in registros:
            id = int(registro[0])
            nome = registro[1]
            quantidade = int(registro[2])
            preco = float(registro[3])
            produtos.append(Produto(id, nome, quantidade, preco))
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)
    return produtos

def consultar_produtos_sem_estoque_db():
    comando = "select * from produto where quantidade = 0;"
    produtos = []
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando)
        registros = cursor.fetchall()
        for registro in registros:
            id = int(registro[0])
            nome = registro[1]
            quantidade = int(registro[2])
            preco = float(registro[3])
            produtos.append(Produto(id, nome, quantidade, preco))
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)
    return produtos