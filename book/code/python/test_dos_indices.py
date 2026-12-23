import random

import pytest

from dos_indices import par_que_suma, tramo_mas_corto


class Contada(list):
    """Una lista que cuenta cuántas veces se lee un elemento."""

    leidas = 0

    def __getitem__(self, i):
        self.leidas += len(range(*i.indices(len(self)))) if isinstance(i, slice) else 1
        return super().__getitem__(i)


def test_el_ejemplo_del_libro():
    assert par_que_suma([1, 3, 4, 6, 8, 11], 10) == (2, 3)  # 4 + 6
    assert tramo_mas_corto([2, 3, 1, 2, 4, 3], 7) == (4, 6)  # 4 + 3


@pytest.mark.parametrize("datos, meta", [([], 0), ([5], 10), ([1, 2, 3], 7), ([1, 2, 3], 2)])
def test_no_hay_par(datos, meta):
    assert par_que_suma(datos, meta) is None


def test_un_par_puede_repetir_el_valor_pero_no_el_elemento():
    assert par_que_suma([5, 5], 10) == (0, 1)


def test_el_par_contra_probarlos_todos():
    azar = random.Random(1)
    for _ in range(500):
        datos = sorted(azar.randint(-9, 9) for _ in range(azar.randint(0, 8)))
        meta = azar.randint(-15, 15)
        pares = {(i, j) for j in range(len(datos)) for i in range(j) if datos[i] + datos[j] == meta}
        par = par_que_suma(datos, meta)
        assert par in pares if pares else par is None


def test_el_par_exige_la_lista_ordenada():
    assert par_que_suma([6, 1, 4], 10) == (0, 2)  # a veces resulta igual
    assert par_que_suma([4, 6, 1], 10) is None  # y a veces no: 4 + 6 está


@pytest.mark.parametrize("valores, meta, tramo", [([], 1, None), ([1, 1], 3, None), ([3], 3, (0, 1)),
                                                  ([1, 9, 1], 5, (1, 2)), ([0, 0, 2, 0], 2, (2, 3))])
def test_tramos(valores, meta, tramo):
    assert tramo_mas_corto(valores, meta) == tramo


def test_el_tramo_contra_probarlos_todos():
    azar = random.Random(2)
    for _ in range(500):
        valores = [azar.randint(0, 6) for _ in range(azar.randint(0, 9))]
        meta = azar.randint(1, 20)
        largos = [j - i for j in range(len(valores) + 1) for i in range(j) if sum(valores[i:j]) >= meta]
        tramo = tramo_mas_corto(valores, meta)
        if tramo is None:
            assert not largos
        else:
            assert sum(valores[slice(*tramo)]) >= meta and tramo[1] - tramo[0] == min(largos)


def test_con_negativos_el_tramo_se_puede_perder():
    # achicar puede subir la suma, y el ciclo no lo ve: el 5 solo ya alcanza
    assert tramo_mas_corto([-4, 5], 3) is None


def test_los_dos_leen_cada_elemento_un_numero_fijo_de_veces():
    n = 1000
    datos = Contada(range(0, 2 * n, 2))
    assert par_que_suma(datos, 2 * n + 1) is None  # pares contra una meta impar: se mueven los dos índices
    assert datos.leidas == 2 * (n - 1)
    valores = Contada([1] * n)
    assert tramo_mas_corto(valores, 10) == (0, 10)
    assert valores.leidas <= n  # las que salen; las que entran las lee el for
