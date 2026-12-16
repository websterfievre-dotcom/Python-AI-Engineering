import pytest
from src.calcula import dividir

def test_dividir():
    assert dividir(3, 2) == 1.5

def test_dividir_por_zero():
    with pytest.raises(ZeroDivisionError):
        dividir(3, 0)