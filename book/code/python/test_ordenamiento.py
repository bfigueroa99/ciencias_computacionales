"""Pruebas de los algoritmos de ordenamiento del capítulo 'Algoritmos y Estructuras de Datos'.

Correr desde la raíz del repo:  python3 -m pytest book/code
"""

import random

import pytest
from burbuja import ordenar_burbuja
from insercion import ordenar_insercion
from mezcla import ordenar_mezcla

ALGORITMOS = [ordenar_burbuja, ordenar_insercion, ordenar_mezcla]


@pytest.mark.parametrize("ordenar", ALGORITMOS)
@pytest.mark.parametrize(
    "entrada",
    [
        [],
        [1],
        [2, 1],
        [5, 2, 4, 6, 1, 3],
        [3, 3, 1, 1, 2],
        [-4, 0, 7, -1],
        list(range(10)),
        list(range(10, 0, -1)),
        ["pera", "manzana", "uva"],
    ],
)
def test_ordena_igual_que_sorted(ordenar, entrada):
    assert ordenar(entrada) == sorted(entrada)


@pytest.mark.parametrize("ordenar", ALGORITMOS)
def test_no_modifica_la_lista_original(ordenar):
    original = [3, 1, 2]
    ordenar(original)
    assert original == [3, 1, 2]


@pytest.mark.parametrize("ordenar", ALGORITMOS)
def test_listas_aleatorias(ordenar):
    rng = random.Random(2026)
    for _ in range(200):
        datos = [rng.randint(-50, 50) for _ in range(rng.randint(0, 40))]
        assert ordenar(datos) == sorted(datos)


@pytest.mark.parametrize("ordenar", ALGORITMOS)
def test_es_estable(ordenar):
    # Pares (clave, etiqueta): los de igual clave deben conservar su orden relativo.
    datos = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (0, "e")]
    resultado = ordenar(datos, clave=lambda par: par[0])
    assert resultado == [(0, "e"), (1, "b"), (1, "d"), (2, "a"), (2, "c")]
