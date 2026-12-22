"""Pruebas de book/code/python/subconjuntos.py: todos los subconjuntos."""
import itertools
import random

from subconjuntos import subconjuntos, suma_exacta


def _referencia(datos):
    """Todos los subconjuntos según itertools, como multiconjuntos ordenados."""
    return sorted(
        sorted(c)
        for r in range(len(datos) + 1)
        for c in itertools.combinations(datos, r)
    )


def test_vacio_tiene_un_subconjunto():
    assert subconjuntos([]) == [[]]


def test_un_elemento():
    assert sorted(subconjuntos([7])) == [[], [7]]


def test_son_dos_a_la_n():
    for n in range(0, 11):
        assert len(subconjuntos(list(range(n)))) == 2 ** n


def test_contra_itertools():
    rng = random.Random(5)
    for _ in range(100):
        datos = rng.choices(range(10), k=rng.randint(0, 8))
        obtenidos = sorted(sorted(s) for s in subconjuntos(datos))
        assert obtenidos == _referencia(datos)


def test_con_repetidos_cuenta_posiciones():
    # [1, 1] tiene cuatro subconjuntos por posición: [], [1], [1], [1, 1].
    assert sorted(subconjuntos([1, 1])) == [[], [1], [1], [1, 1]]


def test_conserva_el_orden_de_la_entrada():
    for s in subconjuntos([3, 1, 2]):
        assert s == [x for x in [3, 1, 2] if x in s]


def test_no_modifica_la_entrada():
    datos = [4, 5, 6]
    subconjuntos(datos)
    assert datos == [4, 5, 6]


def test_suma_exacta_encuentra():
    # La máscara 20 = 0b010100 es [4, 5]: la primera que suma 9.
    assert suma_exacta([3, 34, 4, 12, 5, 2], 9) == ([4, 5], 21)


def test_suma_exacta_solo_sirve_el_conjunto_completo():
    assert suma_exacta([1, 2], 3) == ([1, 2], 4)


def test_suma_exacta_sin_solucion_revisa_todos():
    for n in range(0, 12):
        datos = [2] * n
        assert suma_exacta(datos, 1) == (None, 2 ** n)


def test_suma_exacta_objetivo_cero_es_el_vacio():
    assert suma_exacta([5, 6], 0) == ([], 1)


def test_suma_exacta_contra_fuerza_bruta():
    rng = random.Random(8)
    for _ in range(200):
        datos = rng.choices(range(1, 15), k=rng.randint(0, 8))
        objetivo = rng.randint(0, 40)
        hay = any(sum(s) == objetivo for s in _referencia(datos))
        sub, _ = suma_exacta(datos, objetivo)
        assert (sub is not None) == hay
        if sub is not None:
            assert sum(sub) == objetivo
            assert sorted(sub) in _referencia(datos)
