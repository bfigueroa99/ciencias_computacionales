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


def test_cuenta_tambien_la_mirada_que_acierta():
    assert [busqueda_binaria([1, 3, 5], x) for x in (3, 1, 5)] == [(1, 1), (0, 2), (2, 2)]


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


def test_con_repetidos_da_alguna_posicion_valida():
    rng = random.Random(3)
    for _ in range(300):
        datos = sorted(rng.choices(range(10), k=rng.randint(1, 25)))
        x = rng.choice(datos)
        i, _ = busqueda_binaria(datos, x)
        assert datos[i] == x


def test_la_cota_vale_para_todo_n():
    # Para n >= 1, n.bit_length() es exactamente floor(log2 n) + 1; para n = 0 es 0.
    for n in range(0, 300):
        datos = list(range(n))
        miradas = [busqueda_binaria(datos, x)[1] for x in range(-1, n + 1)]
        assert max(miradas) == n.bit_length()  # y hay un x que las necesita todas


def test_cuantas_comparaciones():
    datos = list(range(1_000_000))
    # Lineal: el último elemento obliga a mirarlos todos.
    assert busqueda_lineal(datos, 999_999) == (999_999, 1_000_000)
    # Binaria: a lo más floor(log2 n) + 1 miradas, aunque no esté.
    tope = math.floor(math.log2(len(datos))) + 1
    for x in (0, 999_999, 500_000, -1, 2_000_000):
        assert busqueda_binaria(datos, x)[1] <= tope
