import itertools
import math
import random

import pytest
from conteo import minimo_de_comparaciones, ordenar_conteo
from mezcla import ordenar_mezcla


def _comparaciones(datos):
    veces = 0

    class Numero(int):
        def __le__(self, otro):
            nonlocal veces
            veces += 1
            return int(self) <= int(otro)

    ordenar_mezcla([Numero(x) for x in datos])
    return veces


def test_el_minimo_contra_los_logaritmos():
    assert [minimo_de_comparaciones(n) for n in range(6)] == [0, 0, 1, 3, 5, 7]
    for n in range(1, 40):
        k = minimo_de_comparaciones(n)
        assert 2 ** k >= math.factorial(n) and (k == 0 or 2 ** (k - 1) < math.factorial(n))


def test_la_mezcla_nunca_baja_del_minimo_en_su_peor_caso():
    peores = [max(map(_comparaciones, itertools.permutations(range(n)))) for n in range(1, 8)]
    minimos = [minimo_de_comparaciones(n) for n in range(1, 8)]
    assert all(peor >= minimo for peor, minimo in zip(peores, minimos))
    assert (peores[3], minimos[3]) == (5, 5)  # con 4 datos llega justo
    assert (peores[4], minimos[4]) == (8, 7)  # con 5, no


def test_las_cifras_del_libro_con_un_millon():
    n = 10 ** 6
    assert 18.4e6 < math.lgamma(n + 1) / math.log(2) < 18.5e6  # log2(n!)
    # el peor caso de la mezcla cumple peor(n) = peor(n // 2) + peor(n - n // 2) + n - 1
    peor = {1: 0}

    def cuantas(m):
        if m not in peor:
            peor[m] = cuantas(m // 2) + cuantas(m - m // 2) + m - 1
        return peor[m]

    assert 18.9e6 < cuantas(n) < 19e6


@pytest.mark.parametrize("datos, tope", [([], 0), ([0], 0), ([2, 2, 2], 2), ([3, 1, 3, 0, 1], 3)])
def test_conteo_en_los_bordes(datos, tope):
    copia = list(datos)
    assert ordenar_conteo(datos, tope) == sorted(datos)
    assert datos == copia


def test_conteo_contra_sorted_con_clave():
    azar = random.Random(67)
    for _ in range(200):
        tope = azar.randint(0, 9)
        datos = [(azar.randint(0, tope), i) for i in range(azar.randint(0, 30))]
        # con el índice como etiqueta, un empate dado vuelta se nota
        assert ordenar_conteo(datos, tope, clave=lambda par: par[0]) == sorted(datos, key=lambda par: par[0])


def test_conteo_no_compara():
    class Sin:
        def __init__(self, k):
            self.k = k

        def __lt__(self, otro):
            raise AssertionError("comparó")

        __gt__ = __le__ = __ge__ = __lt__

    assert [x.k for x in ordenar_conteo([Sin(2), Sin(0), Sin(1)], 2, clave=lambda x: x.k)] == [0, 1, 2]


def test_conteo_reclama_una_clave_mayor_que_el_tope():
    with pytest.raises(IndexError):
        ordenar_conteo([4], 3)


def test_una_clave_negativa_sale_mal_y_sin_error():
    assert ordenar_conteo([1, -1, 0], 2) == [0, 1, -1]  # -1 se cuenta como 2
