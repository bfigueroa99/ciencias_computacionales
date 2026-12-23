"""Pruebas de Pila y Cola (sección 'Estructuras de Datos Lineales').

Correr desde la raíz del repo:  python3 -m pytest book/code
"""

import pytest
from cola import Cola
from pila import Pila


def test_pila_lifo():
    pila = Pila()
    for x in (1, 2, 3):
        pila.apilar(x)
    assert len(pila) == 3
    assert pila.cima() == 3
    assert [pila.desapilar() for _ in range(3)] == [3, 2, 1]
    assert pila.esta_vacia()


def test_pila_vacia_lanza_error():
    pila = Pila()
    with pytest.raises(IndexError, match="pila vacía"):
        pila.desapilar()
    with pytest.raises(IndexError, match="pila vacía"):
        pila.cima()


def test_cola_fifo():
    cola = Cola()
    for x in "abc":
        cola.encolar(x)
    assert len(cola) == 3
    assert cola.frente() == "a"
    assert [cola.desencolar() for _ in range(3)] == ["a", "b", "c"]
    assert cola.esta_vacia()


def test_cola_vacia_lanza_error():
    cola = Cola()
    with pytest.raises(IndexError, match="cola vacía"):
        cola.desencolar()
    with pytest.raises(IndexError, match="cola vacía"):
        cola.frente()


def test_cola_intercalada():
    cola = Cola()
    cola.encolar(1)
    cola.encolar(2)
    assert cola.desencolar() == 1
    cola.encolar(3)
    assert [cola.desencolar(), cola.desencolar()] == [2, 3]


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("", True),
        ("()", True),
        ("([]{})", True),
        ("f(a[0], {b: 1})", True),
        ("(]", False),
        ("((", False),
        ("())", False),
        (")(", False),
    ],
)
def test_parentesis_balanceados(texto, esperado):
    from pila import parentesis_balanceados

    assert parentesis_balanceados(texto) is esperado
