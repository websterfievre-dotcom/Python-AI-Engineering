#pip install flask
#pip install flask_restful

from flask import Flask, make_response, jsonify, request
from flask_restful import Api
from crud_db import *

app = Flask(__name__)
api = Api(app)

@app.route("/contas", methods=["GET"])
def consultar_contas():
    contas = consultar_contas_db()
    resposta = []
    for conta in contas:
        resposta.append(conta.json())
    return make_response(jsonify(resposta), 200)

@app.route("/contas/<int:id>", methods=["GET"])
def consultar_conta(id):
    conta = consultar_conta_db(id)
    if conta:
        return make_response(jsonify(conta.json()), 200)
    return make_response(jsonify({"mensagem": "Erro: conta não encontrada"}), 404)

@app.route("/contas", methods=["POST"])
def criar_conta():
    json = request.get_json()
    if not json:
        return make_response(jsonify({"mensagem": "Erro no JSON"}), 400)
    conta = Conta(nome=json["nome"], saldo=json["saldo"])
    criar_conta_db(conta)
    return make_response(jsonify({"mensagem": "conta incluida"}), 200)

@app.route("/contas/<int:id>", methods=["PUT"])
def atualizar_conta(id):
    json = request.get_json()
    if not json:
        return make_response(jsonify({"mensagem": "Erro no JSON"}), 400)
    conta = atualizar_conta_db(id, json)
    if conta:
        return make_response(jsonify({"mensagem": "conta alterada"}), 200)    
    return make_response(jsonify({"mensagem": "conta não encontrada"}), 404)

@app.route("/contas/<int:id>", methods=["DELETE"])
def excluir_conta(id):
    ok = excluir_conta_db(id)
    if ok:
        return make_response(jsonify({"mensagem": "conta excluida"}), 200)
    return make_response(jsonify({"mensagem": "Erro: conta não encontrada"}), 404)

@app.route("/", methods=["GET"])
def index():
    return make_response(jsonify({"mensagem": "Ola pessoal!!!!!!"}))

app.run(host="localhost", port=5000)
