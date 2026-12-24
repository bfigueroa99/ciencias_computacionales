"""Pruebas de los ejemplos de tipos de datos (book/code/python/tipos.py)."""
import math
import random

from tipos import agregar_en_el_lugar, agregar_sin_tocar, casi_iguales, sin_repetidos


def test_float_no_es_exacto_pero_casi_iguales_si():
    assert 0.1 + 0.2 != 0.3
    assert casi_iguales(0.1 + 0.2, 0.3)
    assert not casi_iguales(0.1, 0.2)


def test_int_tiene_precision_arbitraria_y_bool_es_int():
    assert 2**100 == 1267650600228229401496703205376
    assert True + True == 2
    assert isinstance(True, int)


def test_agregar_sin_tocar_no_cambia_la_original():
    original = [1, 2]
    nueva = agregar_sin_tocar(original, 3)
    assert nueva == [1, 2, 3]
    assert original == [1, 2]
    assert nueva is not original
    assert agregar_sin_tocar([], "a") == ["a"]


def test_agregar_en_el_lugar_lo_ve_el_alias():
    a = [1, 2]
    b = a  # b no es una copia: es otro nombre para la misma lista
    agregar_en_el_lugar(b, 3)
    assert a == [1, 2, 3]
    assert a is b


def test_repetir_una_lista_no_la_copia():
    filas = [[0] * 3] * 2
    filas[0][0] = 7
    assert filas == [[7, 0, 0], [7, 0, 0]]
    distintas = [[0] * 3 for _ in range(2)]
    distintas[0][0] = 7
    assert distintas == [[7, 0, 0], [0, 0, 0]]


def test_las_tuplas_y_los_textos_no_cambian():
    t = (1, 2)
    s = "hola"
    for inmutable in (t, s):
        try:
            inmutable[0] = 9
        except TypeError:
            pass
        else:
            raise AssertionError("un inmutable aceptó una asignación")
    assert t == (1, 2) and s == "hola"


def test_sin_repetidos_bordes():
    assert sin_repetidos([]) == []
    assert sin_repetidos([7]) == [7]
    assert sin_repetidos([3, 1, 3, 2, 1]) == [3, 1, 2]
    assert sin_repetidos("banana") == ["b", "a", "n"]


def test_sin_repetidos_contra_referencia():
    rng = random.Random(7)
    for _ in range(200):
        valores = [rng.randint(0, 9) for _ in range(rng.randint(0, 20))]
        esperado = []
        for v in valores:
            if v not in esperado:
                esperado.append(v)
        assert sin_repetidos(valores) == esperado


def test_cerca_de_cero_hace_falta_abs_tol():
    diferencia = 0.1 + 0.2 - 0.3  # unos 5.6e-17, no 0
    assert diferencia != 0
    assert not casi_iguales(diferencia, 0.0)  # sin abs_tol, contra 0 solo vale un 0 exacto
    assert not math.isclose(diferencia, 0.0, rel_tol=0.5)  # por grande que sea rel_tol
    assert casi_iguales(diferencia, 0.0, abs_tol=1e-9)
    assert not casi_iguales(0.001, 0.0, abs_tol=1e-9)
