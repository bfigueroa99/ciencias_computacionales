"""Pruebas de kesimo.py: el k-ésimo contra ordenar todo, y cuánto mira."""
import random

import pytest
from kesimo import k_esimo


@pytest.fixture(autouse=True)
def _misma_suerte():
    estado = random.getstate()
    random.seed(80)
    yield
    random.setstate(estado)


def _mirados(datos, k):
    """Cuántas veces mira la clave de un elemento."""
    veces = 0

    def clave(x):
        nonlocal veces
        veces += 1
        return x

    assert k_esimo(datos, k, clave) == sorted(datos)[k]
    return veces


def test_da_lo_mismo_que_ordenar():
    for _ in range(300):
        datos = [random.randint(-5, 5) for _ in range(random.randint(1, 12))]
        copia = list(datos)
        assert [k_esimo(datos, k) for k in range(len(datos))] == sorted(datos)
        assert datos == copia


def test_con_clave():
    palabras = ["durazno", "uva", "pera"]
    assert [k_esimo(palabras, k, clave=len) for k in range(3)] == ["uva", "pera", "durazno"]


@pytest.mark.parametrize("datos, k", [([], 0), ([7], 1), ([7, 8], -1)])
def test_una_posicion_que_no_hay(datos, k):
    with pytest.raises(IndexError):
        k_esimo(datos, k)


def test_el_ejemplo_del_libro(monkeypatch):
    pivotes = iter([3, 2])  # el 2, que está al final, y después el 4
    monkeypatch.setattr("kesimo.random.randrange", lambda inicio, fin: next(pivotes))
    assert k_esimo([5, 1, 4, 2], 2) == 4
    assert list(pivotes) == []


def test_en_promedio_mira_un_multiplo_de_n():
    for n in (1001, 4001):
        for datos in (range(n), random.sample(range(n), n)):
            por_elemento = sum(_mirados(datos, n // 2) for _ in range(60)) / 60 / n
            assert 2.7 < por_elemento < 4  # el libro: cerca de 3,4 con n grande


def test_los_repetidos_no_cuestan():
    assert _mirados([7] * 1000, 500) == 1001
