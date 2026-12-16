from conexao import *
from models import Conta

def incluir_conta_db(conta):
    comando = "insert into conta (nome, saldo) values (%s, %s);"
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando, (conta.nome, conta.saldo))
        conn.commit()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)

def alterar_conta_db(conta):
    comando = "update conta set nome = %s, saldo = %s where id = %s;"
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando, (conta.nome, conta.saldo, conta.id))
        conn.commit()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)

def excluir_conta_db(conta):
    comando = "delete from conta where id = %s;"
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando, (conta.id,))
        conn.commit()
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)

def consultar_conta_db(id):
    comando = "select * from conta where id = %s;"
    contas = None
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando, (id,))
        registro = cursor.fetchone()
        if registro:
            conta = Conta(registro[0], registro[1], registro[2])
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)
    return conta 

def consultar_contas_db():
    comando = "select * from conta;"
    contas = []
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(comando)
        registros = cursor.fetchall()
        for registro in registros:
            contas.append(Conta(registro[0], registro[1], registro[2]))
    except Exception as ex:
        print(ex)
    finally:
        desconectar(conn)
    return contas