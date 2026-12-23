"""Pruebas del arreglo dinámico (sección 'Listas').

Correr desde la raíz del repo:  python3 -m pytest book/code
"""

import random
import weakref

import pytest
from arreglo import ArregloDinamico


def test_vacio():
    a = ArregloDinamico()
    assert len(a) == 0
    assert a.capacidad == 1
    with pytest.raises(IndexError):
        a[0]
    with pytest.raises(IndexError):
        a.sacar()


def test_agregar_leer_y_escribir():
    a = ArregloDinamico()
    for x in "abc":
        a.agregar(x)
    assert [a[i] for i in range(len(a))] == ["a", "b", "c"]
    a[1] = "z"
    assert a[1] == "z"
    assert a[-1] == "c"
    with pytest.raises(IndexError):
        a[3]
    with pytest.raises(IndexError):
        a[-4] = "x"


def test_la_capacidad_se_duplica_al_llenarse():
    a = ArregloDinamico()
    capacidades = []
    for x in range(9):
        a.agregar(x)
        capacidades.append(a.capacidad)
        assert len(a._bloque) == a.capacidad
    assert capacidades == [1, 2, 4, 4, 8, 8, 8, 8, 16]


def test_agregar_n_veces_copia_menos_de_2n_elementos():
    # Costo amortizado O(1): sumando todas las copias, cada agregar paga menos de 2.
    for n, copias in [(1, 0), (2, 1), (3, 1 + 2), (5, 1 + 2 + 4), (1000, 1023), (1025, 2047)]:
        a = ArregloDinamico()
        for x in range(n):
            a.agregar(x)
        assert a.copias == copias < 2 * n


def test_sacar_devuelve_el_ultimo():
    a = ArregloDinamico()
    for x in (1, 2, 2):
        a.agregar(x)
    assert a.sacar() == 2
    assert a.sacar() == 2
    assert len(a) == 1 and a[0] == 1


class _Cosa:
    pass


def test_sacar_suelta_la_referencia():
    a = ArregloDinamico()
    cosa = _Cosa()
    ref = weakref.ref(cosa)
    a.agregar(cosa)
    del cosa
    assert a.sacar() is ref()
    assert ref() is None  # el arreglo ya no la retiene


def test_contra_list_con_operaciones_al_azar():
    azar = random.Random(14)
    a, referencia = ArregloDinamico(), []
    for _ in range(2000):
        if referencia and azar.random() < 0.4:
            assert a.sacar() == referencia.pop()
        else:
            x = azar.randint(-50, 50)
            a.agregar(x)
            referencia.append(x)
        assert len(a) == len(referencia)
        if referencia:
            assert a[-1] == referencia[-1]
            i = azar.randrange(-len(referencia), len(referencia))
            assert a[i] == referencia[i]
    assert [a[i] for i in range(len(a))] == referencia
