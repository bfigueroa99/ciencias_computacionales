"""Pruebas de book/code/python/dispersion.py: la tabla contra dict, y suman contra fuerza bruta."""
import random
from itertools import combinations

import pytest
from dispersion import TablaHash, suman


class Choca:
    """Clave cuyo hash es siempre el mismo: el peor caso."""

    comparaciones = 0

    def __init__(self, n):
        self.n = n

    def __hash__(self):
        return 7

    def __eq__(self, otra):
        Choca.comparaciones += 1
        return self.n == otra.n


def test_vacia():
    t = TablaHash()
    assert len(t) == 0
    for operacion in (t.obtener, t.quitar):
        with pytest.raises(KeyError):
            operacion("x")


def test_poner_dos_veces_reemplaza():
    t = TablaHash()
    t.poner("a", 1)
    t.poner("a", 2)
    assert (len(t), t.obtener("a")) == (1, 2)


def test_el_choque_del_libro():
    t = TablaHash()
    for clave in (3, 20, 11):
        t.poner(clave, str(clave))
    assert [i for i, c in enumerate(t._casillas) if c] == [3, 4]
    assert [k for k, _ in t._casillas[3]] == [3, 11]
    t.quitar(3)
    assert t.obtener(11) == "11"


def test_contra_dict():
    rng = random.Random(39)
    for _ in range(40):
        t, espejo = TablaHash(rng.choice([1, 2, 8])), {}
        for _ in range(200):
            clave = rng.choice([rng.randint(-20, 20), str(rng.randint(0, 20)), (1, rng.randint(0, 5))])
            if rng.random() < 0.7:
                valor = rng.random()
                t.poner(clave, valor)
                espejo[clave] = valor
            elif clave in espejo:
                t.quitar(clave)
                del espejo[clave]
            else:
                with pytest.raises(KeyError):
                    t.quitar(clave)
            assert len(t) == len(espejo)
        assert all(t.obtener(k) == v for k, v in espejo.items())


def test_nunca_hay_mas_pares_que_casillas():
    t = TablaHash()
    for i in range(1000):
        t.poner(i, i)
        assert len(t) <= len(t._casillas)
    assert len(t._casillas) == 1024


def test_crece_recien_con_mas_pares_que_casillas():
    t = TablaHash(8)
    for i in range(8):
        t.poner(i, i)
    assert len(t._casillas) == 8
    t.poner(8, 8)
    assert len(t._casillas) == 16


def test_si_todas_chocan_buscar_es_lineal():
    t = TablaHash()
    for i in range(100):
        t.poner(Choca(i), i)
    Choca.comparaciones = 0
    assert t.obtener(Choca(99)) == 99
    assert Choca.comparaciones == 100


@pytest.mark.parametrize(
    "numeros, objetivo, esperado",
    [([], 0, None), ([5], 10, None), ([5, 5], 10, (0, 1)), ([2, 7, 11, 15], 9, (0, 1)), ([-3, 4, 3], 0, (0, 2))],
    ids=["vacia", "no-usa-uno-dos-veces", "repetidos", "libro", "negativos"],
)
def test_suman(numeros, objetivo, esperado):
    assert suman(numeros, objetivo) == esperado


def test_suman_contra_fuerza_bruta():
    rng = random.Random(40)
    for _ in range(300):
        numeros = rng.choices(range(-9, 10), k=rng.randint(0, 8))
        objetivo = rng.randint(-15, 15)
        hay = any(a + b == objetivo for a, b in combinations(numeros, 2))
        r = suman(numeros, objetivo)
        assert (r is not None) == hay
        if r:
            i, j = r
            assert i < j and numeros[i] + numeros[j] == objetivo
