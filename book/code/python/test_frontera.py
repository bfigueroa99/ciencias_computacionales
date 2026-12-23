"""Pruebas de book/code/python/frontera.py contra bisect, count y math.isqrt."""
import random
from bisect import bisect_left
from math import isqrt

import pytest
from frontera import cuantas_veces, primera_posicion, primera_que_cumple, raiz_entera


@pytest.mark.parametrize(
    "n, desde, esperado",
    [(0, 0, 0), (1, 0, 0), (1, 1, 1), (5, 0, 0), (5, 3, 3), (5, 5, 5)],
    ids=["vacio", "uno-si", "uno-no", "todos", "algunos", "ninguno"],
)
def test_bordes(n, desde, esperado):
    assert primera_que_cumple(n, lambda i: i >= desde) == esperado


def test_nunca_pregunta_fuera_de_rango_ni_mas_de_lo_prometido():
    for n in range(0, 70):
        for desde in range(n + 1):
            preguntas = []
            primera_que_cumple(n, lambda i: preguntas.append(i) or i >= desde)
            assert all(0 <= i < n for i in preguntas)
            assert len(preguntas) <= n.bit_length()


def test_el_ejemplo_del_libro():
    datos = [1, 3, 3, 3, 7]
    assert primera_posicion(datos, 3) == 1
    assert cuantas_veces(datos, 3) == 3
    assert primera_posicion(datos, 5) == 4
    assert cuantas_veces(datos, 5) == 0


def test_contra_bisect_y_count():
    rng = random.Random(40)
    for _ in range(400):
        datos = sorted(rng.choices(range(8), k=rng.randint(0, 12)))
        for x in range(-1, 9):
            assert primera_posicion(datos, x) == bisect_left(datos, x)
            assert cuantas_veces(datos, x) == datos.count(x)


def test_raiz_entera_contra_isqrt():
    for n in [*range(0, 200), 10**12 - 1, 10**12, 10**12 + 1, 10**40]:
        assert raiz_entera(n) == isqrt(n)


def test_la_raiz_de_un_billon_toma_40_preguntas(monkeypatch):
    preguntas = []

    def contada(n, cumple):
        return primera_que_cumple(n, lambda i: preguntas.append(i) or cumple(i))

    monkeypatch.setattr("frontera.primera_que_cumple", contada)
    assert raiz_entera(10**12) == 10**6
    assert len(preguntas) == 40
