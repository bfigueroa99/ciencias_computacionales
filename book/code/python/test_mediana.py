import random
import statistics

import pytest
from mediana import mediana


def test_cantidad_impar():
    assert mediana([7, 1, 5]) == 5


def test_cantidad_par():
    assert mediana([7, 1, 5, 2]) == 3.5


@pytest.mark.parametrize("numeros, esperada", [([4], 4), ([3, 3], 3), ([-2, 0], -1)])
def test_bordes(numeros, esperada):
    assert mediana(numeros) == esperada


def test_sin_numeros_avisa():
    with pytest.raises(ValueError):
        mediana([])


def test_no_cambia_la_lista():
    numeros = [7, 1, 5]
    mediana(numeros)
    assert numeros == [7, 1, 5]


def test_da_lo_mismo_que_la_de_python():
    azar = random.Random(1)  # con esa semilla, siempre los mismos números
    for _ in range(100):
        numeros = [azar.randint(-9, 9) for _ in range(azar.randint(1, 8))]
        assert mediana(numeros) == statistics.median(numeros)
