class Produto():
    def __init__(self, id, nome, quantidade, preco):
        self.id = id
        self.nome = nome
        self.quantidade = quantidade
        self.preco = preco

    def retornar_csv(self):
        return f"{self.id},{self.nome},{self.quantidade},{self.preco}\n"

    def __str__(self):
        return f"{self.id} {self.nome} {self.quantidade} {self.preco}"