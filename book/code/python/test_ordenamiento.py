"""Pruebas de los algoritmos de ordenamiento del capítulo 'Algoritmos y Estructuras de Datos'.

Correr desde la raíz del repo:  python3 -m pytest book/code
"""

import random

import pytest
from burbuja import ordenar_burbuja
from insercion import ordenar_insercion
from mezcla import ordenar_mezcla
from rapido import ordenar_rapido

ESTABLES = [ordenar_burbuja, ordenar_insercion, ordenar_mezcla]
ALGORITMOS = [*ESTABLES, ordenar_rapido]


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


@pytest.mark.parametrize("ordenar", ESTABLES)
def test_es_estable(ordenar):
    # Pares (clave, etiqueta): los de igual clave deben conservar su orden relativo.
    datos = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (0, "e")]
    resultado = ordenar(datos, clave=lambda par: par[0])
    assert resultado == [(0, "e"), (1, "b"), (1, "d"), (2, "a"), (2, "c")]


class Contado:
    """Un número que cuenta cuántas veces se lo compara."""

    veces = 0

    def __init__(self, n):
        self.n = n

    def __lt__(self, otro):
        Contado.veces += 1
        return self.n < otro.n

    def __gt__(self, otro):
        return otro < self

    def __le__(self, otro):
        return not otro < self


def _comparaciones(ordenar, numeros):
    Contado.veces = 0
    ordenar([Contado(n) for n in numeros])
    return Contado.veces


def test_burbuja_e_insercion_son_lineales_si_ya_esta_ordenada():
    for ordenar in (ordenar_burbuja, ordenar_insercion):
        assert _comparaciones(ordenar, range(200)) == 199
        assert _comparaciones(ordenar, range(200, 0, -1)) == 200 * 199 // 2  # al revés, todos los pares


def test_la_burbuja_para_en_la_primera_pasada_sin_cambios():
    assert _comparaciones(ordenar_burbuja, [1, 0, *range(2, 200)]) == 199 + 198  # una que cambia y una que no


def test_la_insercion_es_lineal_si_casi_esta_ordenada():
    casi = [n ^ 1 for n in range(200)]  # 1, 0, 3, 2, 5, 4...: cada uno a un lugar del suyo
    assert _comparaciones(ordenar_insercion, casi) < 2 * 200


@pytest.mark.parametrize("numeros", [range(256), range(256, 0, -1), random.Random(65).sample(range(256), 256)])
def test_la_mezcla_no_pasa_de_n_log_n(numeros):
    assert 256 * 8 // 2 <= _comparaciones(ordenar_mezcla, numeros) <= 256 * 8


def test_el_rapido_compara_cerca_del_doble_que_la_mezcla():
    rng = random.Random(75)
    listas = [rng.sample(range(1000), 1000) for _ in range(20)]
    rapido, mezcla = (sum(_comparaciones(f, datos) for datos in listas) for f in (ordenar_rapido, ordenar_mezcla))
    assert 1.8 < rapido / mezcla < 2.2


def test_las_cuentas_de_comparaciones_del_libro():
    casi = [2, 3, 4, 5, 1]
    assert (_comparaciones(ordenar_insercion, casi), _comparaciones(ordenar_burbuja, casi)) == (7, 10)
    assert _comparaciones(ordenar_mezcla, [1, 2, 3, 4]) == 4
    assert _comparaciones(ordenar_mezcla, [1, 3, 2, 4]) == 5
