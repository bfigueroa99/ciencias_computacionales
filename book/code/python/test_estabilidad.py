"""Pruebas del ejemplo de estabilidad (sección 'Algoritmos de Ordenamiento').

Correr desde la raíz del repo:  python3 -m pytest book/code
"""

import random

import pytest
from burbuja import ordenar_burbuja
from estabilidad import ALUMNOS, por_curso_y_nombre
from insercion import ordenar_insercion
from mezcla import ordenar_mezcla

def ordenar_python(datos, clave):
    return sorted(datos, key=clave)


ALGORITMOS = [ordenar_burbuja, ordenar_insercion, ordenar_mezcla, ordenar_python]


@pytest.mark.parametrize("ordenar", ALGORITMOS)
def test_el_ejemplo_del_libro(ordenar):
    assert por_curso_y_nombre(ALUMNOS, ordenar) == [
        ("Ana", "1A"), ("Carla", "1A"), ("Diego", "1A"),
        ("Beto", "1B"), ("Elisa", "1B"),
    ]


@pytest.mark.parametrize("ordenar", ALGORITMOS)
@pytest.mark.parametrize("semilla", range(5))
def test_dos_pasadas_estables_igualan_ordenar_por_la_tupla(ordenar, semilla):
    azar = random.Random(semilla)
    alumnos = [(azar.choice("ABCDE"), azar.choice(["1A", "1B", "2A"])) for _ in range(40)]
    esperado = sorted(alumnos, key=lambda a: (a[1], a[0]))
    assert por_curso_y_nombre(alumnos, ordenar) == esperado


def test_bordes():
    assert por_curso_y_nombre([], ordenar_python) == []
    assert por_curso_y_nombre([("Ana", "1A")], ordenar_python) == [("Ana", "1A")]


def test_no_modifica_la_lista_original():
    copia = list(ALUMNOS)
    por_curso_y_nombre(ALUMNOS, ordenar_mezcla)
    assert ALUMNOS == copia


def test_sin_estabilidad_se_pierde_el_orden_por_nombre():
    # Un orden que no respeta los empates (aquí, invertirlos) desarma la primera pasada.
    def inestable(datos, clave):
        return sorted(datos, key=clave, reverse=True)[::-1]

    resultado = por_curso_y_nombre(ALUMNOS, inestable)
    assert [a[1] for a in resultado] == ["1A", "1A", "1A", "1B", "1B"]
    assert resultado != por_curso_y_nombre(ALUMNOS, ordenar_python)
