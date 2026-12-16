import os
import mysql.connector

def conectar():
    conn = None
    try:
        conn = mysql.connector.connect(user="root", password=os.environ["MYSQL_PASSWORD"], database="banco")
    except Exception as ex:
        print(ex)
    return conn

def desconectar(conn):
    if conn:
        conn.close()


#conn = conectar()
#desconectar(conn)