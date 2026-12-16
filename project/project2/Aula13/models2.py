from dataclasses import dataclass

@dataclass
class Conta:
    id: int
    nome: str
    saldo: float

    def creditar(self, valor: float):
        self.saldo += valor

    def debitar(self, valor: float):
        self.saldo -= valor

    def __str__(self):
        return f"{self.id} {self.nome} {self.saldo}"
    
conta = Conta(1, "LP", 100)
conta.id = 2
print(conta)