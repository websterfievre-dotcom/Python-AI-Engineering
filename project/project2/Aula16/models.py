class Conta():
    def __init__(self, id, nome, saldo):
        self.id = id
        self.nome = nome
        self.saldo = saldo

    def creditar(self, valor):
        self.saldo += valor

    def debitar(self, valor):
        self.saldo -= valor

    def retornar_lista(self):
        return [self.id, self.nome, self.saldo]

    def __str__(self):
        return f"{self.id} {self.nome} {self.saldo}"
    