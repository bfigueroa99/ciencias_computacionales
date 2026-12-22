"""Pruebas de book/code/python/aplanar.py: recursión y pila explícita."""
import random
import sys

import pytest
from aplanar import aplanar_con_pila, aplanar_recursivo

AMBAS = [aplanar_recursivo, aplanar_con_pila]


def _anidada(profundidad, valor=7):
    """[[[...[valor]...]]] con `profundidad` niveles de listas."""
    lista = [valor]
    for _ in range(profundidad - 1):
        lista = [lista]
    return lista


@pytest.mark.parametrize("aplanar", AMBAS)
@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ([], []),
        ([1], [1]),
        ([[]], []),
        ([1, [2, [3, [4]]], 5], [1, 2, 3, 4, 5]),
        ([[1, 2], [], [[3]], 4], [1, 2, 3, 4]),
        (["ab", ["c"]], ["ab", "c"]),
    ],
)
def test_aplana_en_orden(aplanar, entrada, esperado):
    assert aplanar(entrada) == esperado


def _al_azar(rng, profundidad):
    if profundidad == 0 or rng.random() < 0.4:
        return rng.randint(0, 9)
    return [_al_azar(rng, profundidad - 1) for _ in range(rng.randint(0, 4))]


def test_las_dos_dan_lo_mismo():
    rng = random.Random(21)
    for _ in range(300):
        datos = [_al_azar(rng, 6) for _ in range(rng.randint(0, 5))]
        assert aplanar_con_pila(datos) == aplanar_recursivo(datos)


@pytest.mark.parametrize("aplanar", AMBAS)
def test_no_modifica_la_entrada(aplanar):
    datos = [1, [2, [3]]]
    aplanar(datos)
    assert datos == [1, [2, [3]]]


def test_la_recursion_revienta_con_mucho_anidamiento():
    # Con el límite por omisión (1000), como dice el libro; se restaura al final.
    viejo = sys.getrecursionlimit()
    sys.setrecursionlimit(1000)
    try:
        with pytest.raises(RecursionError):
            aplanar_recursivo(_anidada(5000))
    finally:
        sys.setrecursionlimit(viejo)


@pytest.mark.parametrize("aplanar", AMBAS)
def test_una_escalera_sale_en_orden(aplanar):
    # [1, [2, [3, ...]]]: un elemento suelto y una sublista en cada nivel.
    escalera = [900]
    for i in range(899, 0, -1):
        escalera = [i, escalera]
    assert aplanar(escalera) == list(range(1, 901))


def test_la_pila_explicita_no():
    assert aplanar_con_pila(_anidada(5000)) == [7]
    assert aplanar_con_pila(_anidada(100_000)) == [7]
