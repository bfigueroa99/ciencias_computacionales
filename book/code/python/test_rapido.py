"""Pruebas de rapido.py. Las de ordenar como los demás están en test_ordenamiento.py."""
import math
import random

import pytest
import rapido
from rapido import ordenar_rapido


@pytest.fixture(autouse=True)
def _misma_suerte():
    estado = random.getstate()
    random.seed(2026)
    yield
    random.setstate(estado)


def _mirados(datos):
    """Cuántas veces mira la clave de un elemento."""
    veces = 0

    def clave(x):
        nonlocal veces
        veces += 1
        return x

    assert ordenar_rapido(datos, clave) == sorted(datos)
    return veces


@pytest.fixture
def mala_suerte(monkeypatch):
    """El pivote que toca es siempre el menor del tramo."""
    original, lista = rapido._ordenar_tramo, None

    def tramo(la_lista, *resto):
        nonlocal lista
        lista = la_lista
        original(la_lista, *resto)

    monkeypatch.setattr(rapido, "_ordenar_tramo", tramo)
    monkeypatch.setattr(rapido.random, "randrange", lambda inicio, fin: min(range(inicio, fin), key=lista.__getitem__))


def test_partir_deja_tres_tramos():
    rng = random.Random(75)
    for _ in range(300):
        datos = [rng.randint(0, 6) for _ in range(rng.randint(1, 12))]
        lista, pivote = list(datos), rng.choice(datos)
        desde, hasta = rapido._partir(lista, 0, len(lista), lambda x: x, pivote)
        assert sorted(lista) == sorted(datos)
        assert all(x < pivote for x in lista[:desde]) and all(x > pivote for x in lista[hasta:])
        assert lista[desde:hasta] == [pivote] * datos.count(pivote)


def test_partir_no_toca_lo_de_afuera():
    lista = [9, 3, 1, 2, 0]
    assert rapido._partir(lista, 1, 4, lambda x: x, 2) == (2, 3)
    assert lista == [9, 1, 2, 3, 0]


def test_el_ejemplo_del_libro():
    lista = [5, 1, 4, 2]
    assert rapido._partir(lista, 0, 4, lambda x: x, 4) == (2, 3)
    assert lista == [2, 1, 4, 5]
    assert rapido._partir(lista, 0, 2, lambda x: x, 2) == (1, 2)
    assert lista == [1, 2, 4, 5]


def test_en_promedio_es_n_log_n_tambien_si_ya_esta_en_orden():
    n = 1000
    for datos in (range(n), range(n, 0, -1), random.sample(range(n), n)):
        promedio = sum(_mirados(datos) for _ in range(40)) / 40
        assert n * math.log2(n) < promedio < 1.39 * n * math.log2(n)


def test_con_la_peor_suerte_es_cuadratico(mala_suerte):
    n = 200
    assert _mirados(random.sample(range(n), n)) == sum(range(2, n + 1)) + n - 1  # y una más por cada pivote


def test_los_repetidos_no_cuestan():
    assert _mirados([7] * 1000) == 1001


def _mas_honda(monkeypatch, datos):
    """Cuántas llamadas llega a haber una dentro de otra, contando la primera."""
    original, honda, mayor = rapido._ordenar_tramo, 0, 0

    def contada(*args):
        nonlocal honda, mayor
        honda += 1
        mayor = max(mayor, honda)
        original(*args)
        honda -= 1

    monkeypatch.setattr(rapido, "_ordenar_tramo", contada)
    assert ordenar_rapido(datos) == sorted(datos)
    return mayor


@pytest.mark.parametrize("datos", [range(3000), range(3000, 0, -1), [n ^ 1 for n in range(3000)]])
def test_nunca_hay_mas_de_log_n_llamadas_pendientes(monkeypatch, datos):
    assert _mas_honda(monkeypatch, datos) <= math.log2(3000) + 1


def test_ni_con_la_peor_suerte_se_acumulan_llamadas(monkeypatch, mala_suerte):
    assert _mas_honda(monkeypatch, range(300)) == 2  # el lado corto siempre está vacío


def test_no_es_estable():
    assert ordenar_rapido([(2, "a"), (2, "b"), (1, "c")], clave=lambda par: par[0]) == [(1, "c"), (2, "b"), (2, "a")]
