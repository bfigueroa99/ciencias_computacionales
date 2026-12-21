"""Pruebas de book/code/python/busqueda.py: búsqueda lineal y binaria."""
import bisect
import math
import random

from busqueda import busqueda_binaria, busqueda_lineal


def test_bordes():
    for buscar in (busqueda_lineal, busqueda_binaria):
        assert buscar([], 5) == (-1, 0)
        assert buscar([5], 5)[0] == 0
        assert buscar([5], 4)[0] == -1
        assert buscar([1, 3, 5, 7], 7)[0] == 3
        assert buscar([1, 3, 5, 7], 1)[0] == 0
        assert buscar([1, 3, 5, 7], 4)[0] == -1


def test_lineal_devuelve_la_primera_aparicion():
    assert busqueda_lineal([4, 2, 4], 4) == (0, 1)


def test_contra_referencia():
    rng = random.Random(11)
    for _ in range(300):
        datos = sorted(rng.sample(range(100), rng.randint(0, 30)))
        x = rng.randint(-5, 105)
        i = bisect.bisect_left(datos, x)
        esperado = i if i < len(datos) and datos[i] == x else -1
        assert busqueda_lineal(datos, x)[0] == esperado
        assert busqueda_binaria(datos, x)[0] == esperado


def test_cuantas_comparaciones():
    datos = list(range(1_000_000))
    # Lineal: el último elemento obliga a mirarlos todos.
    assert busqueda_lineal(datos, 999_999) == (999_999, 1_000_000)
    # Binaria: a lo más floor(log2 n) + 1 miradas, aunque no esté.
    tope = math.floor(math.log2(len(datos))) + 1
    for x in (0, 999_999, 500_000, -1, 2_000_000):
        assert busqueda_binaria(datos, x)[1] <= tope
