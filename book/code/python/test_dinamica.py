"""Pruebas de dinamica.py y fibonacci.py contra referencias por fuerza bruta."""
import itertools
import random
import tracemalloc

import pytest
from dinamica import hay_suma, menos_monedas
from fibonacci import fibonacci, fibonacci_memo
from subconjuntos import suma_exacta


def test_fibonacci_y_cuantas_llamadas_hace():
    for n, valor, directas, con_memo in [(0, 0, 1, 1), (1, 1, 1, 1), (10, 55, 177, 19)]:
        a, b = [], []
        assert fibonacci(n, a) == fibonacci_memo(n, b) == valor
        assert (len(a), len(b)) == (directas, con_memo)


def test_las_cifras_del_libro_con_30():
    b = []
    assert fibonacci_memo(30, b) == 832_040 and len(b) == 59
    # llamadas(n) = 1 + llamadas(n-1) + llamadas(n-2): lo que haría la versión directa
    antes, ahora = 1, 1
    for _ in range(29):
        antes, ahora = ahora, 1 + antes + ahora
    assert ahora == 2_692_537


def test_el_memo_no_queda_de_una_llamada_a_otra():
    a, b = [], []
    fibonacci_memo(10, a)
    fibonacci_memo(10, b)
    assert len(a) == len(b) == 19


def test_la_tabla_del_libro():
    pagos = [menos_monedas([1, 3, 4], m) for m in range(7)]
    assert [len(p) for p in pagos] == [0, 1, 2, 1, 1, 2, 2]
    assert [p[0] for p in pagos[1:]] == [1, 1, 3, 4, 1, 3]
    assert pagos[6] == [3, 3]


def _con_la_mas_grande(monedas, monto):
    cuantas = 0
    for c in sorted(monedas, reverse=True):
        cuantas += monto // c
        monto %= c
    return cuantas


def test_la_mas_grande_primero_falla_con_1_3_4_y_no_con_las_de_chile():
    assert _con_la_mas_grande([1, 3, 4], 6) == 3
    chile = [10, 50, 100, 500]
    for monto in range(0, 2001, 10):
        assert _con_la_mas_grande(chile, monto) == len(menos_monedas(chile, monto))


@pytest.mark.parametrize("monedas, monto", [([], 3), ([5], 3), ([3, 5], 4), ([2], 7)])
def test_no_se_puede_pagar(monedas, monto):
    assert menos_monedas(monedas, monto) is None


def test_menos_monedas_contra_fuerza_bruta():
    rng = random.Random(48)
    for _ in range(80):
        monedas = rng.sample(range(1, 9), rng.randint(1, 3))
        monto = rng.randint(0, 12)
        minimo = next(
            (k for k in range(monto + 1)
             if any(sum(c) == monto for c in itertools.combinations_with_replacement(monedas, k))),
            None,
        )
        pago = menos_monedas(monedas, monto)
        if minimo is None:
            assert pago is None
        else:
            assert sum(pago) == monto and len(pago) == minimo and set(pago) <= set(monedas)


def test_hay_suma_contra_la_fuerza_bruta_del_libro():
    rng = random.Random(48)
    for _ in range(200):
        datos = [rng.randint(0, 9) for _ in range(rng.randint(0, 7))]
        objetivo = rng.randint(0, 40)
        assert hay_suma(datos, objetivo) == (suma_exacta(datos, objetivo)[0] is not None)


def test_hay_suma_usa_cada_elemento_una_vez():
    assert not hay_suma([5], 10)
    assert hay_suma([5, 5], 10)


def test_hay_suma_no_anota_sumas_mas_grandes_que_el_objetivo():
    # 2, 4, 8…: sin ese corte serían 2^18 sumas distintas (varios MB), y no a lo más 1000.
    tracemalloc.start()
    try:
        assert not hay_suma([2 ** i for i in range(1, 19)], 999)
        maximo = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert maximo < 500_000


def test_el_memo_recursivo_topa_con_el_limite_de_llamadas():
    with pytest.raises(RecursionError):
        fibonacci_memo(1000, [])
