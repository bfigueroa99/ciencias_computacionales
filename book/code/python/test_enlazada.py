"""Pruebas de book/code/python/enlazada.py: la lista enlazada contra collections.deque."""
import random
from collections import deque

import pytest
from enlazada import ListaEnlazada, Nodo, insertar_despues


def _nodos(lista):
    nodo, res = lista.cabeza, []
    while nodo is not None:
        res.append(nodo)
        nodo = nodo.siguiente
    return res


@pytest.mark.parametrize(
    "datos",
    [[], [7], [1, 2, 3], [2, 2], [None, 0, ""]],
    ids=["vacia", "uno", "varios", "repetidos", "valores-falsos"],
)
def test_conserva_el_orden_y_se_puede_recorrer_dos_veces(datos):
    lista = ListaEnlazada(datos)
    assert list(lista) == datos
    assert list(lista) == datos


def test_acepta_un_iterador():
    assert list(ListaEnlazada(x * x for x in range(4))) == [0, 1, 4, 9]


def test_sacar_de_una_vacia_es_un_error():
    lista = ListaEnlazada([1])
    assert lista.sacar_del_principio() == 1
    with pytest.raises(IndexError, match="lista vacía"):
        lista.sacar_del_principio()


def test_despues_de_vaciarla_se_puede_volver_a_usar():
    lista = ListaEnlazada([1])
    lista.sacar_del_principio()
    lista.agregar_al_principio(2)
    assert list(lista) == [2]


def test_contra_deque():
    rng = random.Random(36)
    for _ in range(100):
        lista, espejo = ListaEnlazada(), deque()
        for _ in range(60):
            accion = rng.choice(["agregar", "agregar", "sacar", "invertir"])
            if accion == "agregar":
                dato = rng.randint(0, 9)
                lista.agregar_al_principio(dato)
                espejo.appendleft(dato)
            elif accion == "sacar" and espejo:
                assert lista.sacar_del_principio() == espejo.popleft()
            elif accion == "invertir":
                lista.invertir()
                espejo.reverse()
            assert list(lista) == list(espejo)


@pytest.mark.parametrize("n", [0, 1, 2, 5])
def test_invertir_reusa_los_mismos_nodos(n):
    lista = ListaEnlazada(range(n))
    antes = _nodos(lista)
    lista.invertir()
    despues = _nodos(lista)
    assert [id(x) for x in despues] == [id(x) for x in reversed(antes)]


def test_insertar_despues_en_el_medio_y_al_final():
    lista = ListaEnlazada([1, 3])
    insertar_despues(lista.cabeza, 2)
    insertar_despues(_nodos(lista)[-1], 4)
    assert list(lista) == [1, 2, 3, 4]


def test_insertar_despues_no_mira_el_resto():
    nodo = Nodo(1, "resto")  # si recorriera el resto, un texto no tiene .siguiente
    insertar_despues(nodo, 2)
    assert nodo.siguiente.dato == 2
    assert nodo.siguiente.siguiente == "resto"


def test_invertir_una_larga_no_usa_recursion():
    lista = ListaEnlazada(range(50_000))
    lista.invertir()
    assert lista.sacar_del_principio() == 49_999
