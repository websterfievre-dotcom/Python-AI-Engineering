import pytest
from src.calcula import Calcula

@pytest.fixture(scope="session")
def calc():
    c = Calcula()
    c.op1, c.op2 = 3, 2
    return c

def test_somar(calc):
    assert calc.somar() == 5

def test_subtrair(calc):
    assert calc.subtrair() == 1

def test_multiplicar(calc):
    assert calc.multiplicar() == 6

def test_dividir(calc):
    assert calc.dividir() == 1.5

def test_dividir_por_zero(calc):
    calc.op2 = 0
    with pytest.raises(ZeroDivisionError):
        calc.dividir()

@pytest.mark.parametrize("op1, op2, result", [
    (2, 4, 6),
    (-1, 3, 2),
    (0, 0 , 0),
    (1, 1, 3)
])

def test_somar_param(calc, op1, op2, result):
    calc.op1, calc.op2 = op1, op2
    assert calc.somar() == result