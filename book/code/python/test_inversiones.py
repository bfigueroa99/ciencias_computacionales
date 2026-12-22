"""Pruebas de book/code/python/inversiones.py: contar inversiones con la mezcla."""
import random

from burbuja import ordenar_burbuja
from inversiones import contar_inversiones


def _fuerza_bruta(datos, clave=lambda x: x):
    n = len(datos)
    return sum(
        1
        for i in range(n)
        for j in range(i + 1, n)
        if clave(datos[i]) > clave(datos[j])
    )


def test_bordes():
    assert contar_inversiones([]) == ([], 0)
    assert contar_inversiones([7]) == ([7], 0)
    assert contar_inversiones([1, 2]) == ([1, 2], 0)
    assert contar_inversiones([2, 1]) == ([1, 2], 1)


def test_los_ejemplos_del_libro():
    assert contar_inversiones([5, 1, 4, 2]) == ([1, 2, 4, 5], 4)
    assert contar_inversiones([2, 3, 4, 5, 1]) == ([1, 2, 3, 4, 5], 4)


def test_al_reves_son_todas_las_parejas():
    for n in range(0, 30):
        datos = list(range(n, 0, -1))
        assert contar_inversiones(datos)[1] == n * (n - 1) // 2


def test_los_iguales_no_son_inversiones():
    assert contar_inversiones([3, 3, 3]) == ([3, 3, 3], 0)
    assert contar_inversiones([2, 1, 1]) == ([1, 1, 2], 2)


def test_contra_fuerza_bruta_y_sorted():
    rng = random.Random(13)
    for _ in range(300):
        datos = rng.choices(range(10), k=rng.randint(0, 40))
        ordenada, inversiones = contar_inversiones(datos)
        assert ordenada == sorted(datos)
        assert inversiones == _fuerza_bruta(datos)


def test_con_clave_y_estable():
    datos = [("b", 2), ("a", 1), ("c", 2), ("d", 1)]
    ordenada, inversiones = contar_inversiones(datos, clave=lambda p: p[1])
    assert ordenada == ordenar_burbuja(datos, clave=lambda p: p[1])
    assert inversiones == _fuerza_bruta(datos, clave=lambda p: p[1]) == 3


def test_no_modifica_la_entrada():
    datos = [3, 1, 2]
    contar_inversiones(datos)
    assert datos == [3, 1, 2]


def test_lista_grande_sin_recursion_profunda():
    datos = list(range(5000, 0, -1))
    assert contar_inversiones(datos)[1] == 5000 * 4999 // 2
