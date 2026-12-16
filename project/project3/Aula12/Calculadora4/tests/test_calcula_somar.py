import pytest
from src.calcula import somar

def test_somar_1():
    # Arrange
    op1 = 2
    op2 = 4
    esperado = 6

    # Act
    result = somar(op1, op2)

    # Assert
    assert result == esperado

def test_somar_2():
    result = somar(-1, 3)
    assert result == 2

def test_somar_3():
    assert somar(0, 0) == 0

def test_somar_4():
    assert somar(1, 1) == 3

@pytest.mark.parametrize("op1, op2, result", [
    (2, 4, 6),
    (-1, 3, 2),
    (0, 0 , 0),
    (1, 1, 3)
])

def test_somar_5(op1, op2, result):
    assert somar(op1, op2) == result