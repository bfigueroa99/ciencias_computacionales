"""Pruebas de edicion.py contra una búsqueda que prueba todos los cambios."""
import random

import pytest
from edicion import alinear, tabla_de_edicion


def distancia(a, b):
    return tabla_de_edicion(a, b)[-1][-1]


def _probando_todo(a, b):
    """Desde a, todas las palabras a un cambio, a dos… hasta dar con b."""
    letras = set(b)
    vistas, capa, pasos = {a}, {a}, 0
    while b not in capa:
        capa = {p[:i] + medio + p[i + saca:]
                for p in capa for i in range(len(p) + 1) for saca in (0, 1) for medio in ("", *letras)} - vistas
        vistas |= capa
        pasos += 1
    return pasos


def test_contra_probarlo_todo():
    rng = random.Random(88)
    for _ in range(120):
        a, b = ("".join(rng.choices("abc", k=rng.randint(0, 4))) for _ in range(2))
        assert distancia(a, b) == _probando_todo(a, b), (a, b)


def test_la_alineacion_arma_las_dos_y_cuesta_la_distancia():
    rng = random.Random(89)
    for _ in range(300):
        a, b = ("".join(rng.choices("abc", k=rng.randint(0, 9))) for _ in range(2))
        pares = alinear(a, b)
        assert ("".join(x for x, _ in pares), "".join(y for _, y in pares)) == (a, b)
        assert sum(x != y for x, y in pares) == distancia(a, b) and ("", "") not in pares


@pytest.mark.parametrize("a, b, cuantos", [
    ("", "", 0), ("", "sol", 3), ("sol", "", 3), ("sol", "sol", 0), ("sol", "Sol", 1), ("ab", "ba", 2),
])
def test_bordes(a, b, cuantos):
    assert distancia(a, b) == cuantos == distancia(b, a)


def test_el_ejemplo_del_libro():
    assert distancia("casa", "calle") == 3
    assert alinear("casa", "calle") == [("c", "c"), ("a", "a"), ("", "l"), ("s", "l"), ("a", "e")]


def test_sirve_con_cualquier_secuencia():
    # Líneas en vez de letras, como al comparar dos versiones de un archivo.
    assert distancia(["uno", "dos", "tres"], ["uno", "tres"]) == 1
