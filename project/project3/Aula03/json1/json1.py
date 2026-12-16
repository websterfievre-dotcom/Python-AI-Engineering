import os, json

ARQUIVO_ENTRADA = "turma.json"
ARQUIVO_SAIDA = "aprovacao.json"
APROVACAO = 6

def definir_arquivo(arq):
    dir = os.path.dirname(__file__)
    arq = os.path.join(dir, arq)
    return arq

def ler_turma():
    turma = None
    try:
        with open(arq, mode="r", encoding="utf-8") as arquivo:
            turma = json.load(arquivo)
    except:
        print("Erro: leitura do arquivo")
        exit()
    return turma

def verificar_aprovacao(turma):
    aprovacao = []
    for aluno in turma:
        media = (aluno["nota1"] + aluno["nota2"]) / 2
        if (media >= APROVACAO):
            aprovacao.append({"nome": aluno["nome"], "media": media, "status": "Aprovado"})
        else:
            aprovacao.append({"nome": aluno["nome"], "media": media, "status": "Prova final"}) 
    return aprovacao

def gravar_aprovacao(arq, aprovacao):
    try: 
        with open(arq, mode = "w", encoding="utf-8") as arquivo:
            arquivo.write(json.dumps(aprovacao, indent=4, ensure_ascii=False))
            print("Arquivo gravado")
    except:
        print("Erro: gravaçãod do arquivo")


arq = definir_arquivo(ARQUIVO_ENTRADA)
turma = ler_turma()
aprovacao = verificar_aprovacao(turma)
arq = definir_arquivo(ARQUIVO_SAIDA)
gravar_aprovacao(arq, aprovacao)

