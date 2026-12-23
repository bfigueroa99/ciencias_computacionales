import itertools

import pytest
import reinas as modulo
from reinas import atacada, reinas


def _se_atacan(puestas):
    return any(a == b or abs(a - b) == j - i for (i, a), (j, b) in itertools.combinations(enumerate(puestas), 2))


@pytest.mark.parametrize("n", range(8))
def test_contra_probar_todos_los_ordenes(n):
    # una reina por fila y por columna: cada tablero posible es un orden de las columnas
    buenas = [p for p in itertools.permutations(range(n)) if not _se_atacan(p)]
    assert list(reinas(n)) == buenas


def test_cuantas_hay():
    assert [sum(1 for _ in reinas(n)) for n in range(1, 9)] == [1, 0, 0, 2, 10, 4, 40, 92]


def test_atacada():
    assert not atacada((), 0)
    assert atacada((1,), 1) and atacada((1,), 0) and atacada((1,), 2)
    assert not atacada((1,), 3)
    assert atacada((0, 4), 2) and not atacada((0, 4), 1)  # la diagonal también llega a dos filas


def test_las_cifras_del_libro(monkeypatch):
    preguntas = 0

    def contada(puestas, columna):
        nonlocal preguntas
        preguntas += 1
        return atacada(puestas, columna)

    monkeypatch.setattr(modulo, "atacada", contada)
    assert next(reinas(4)) == (1, 3, 0, 2)
    preguntas = 0
    next(reinas(8))
    assert preguntas == 876
    preguntas = 0
    list(reinas(8))
    assert preguntas == 15_720 and 8 ** 8 == 16_777_216 and 8 ** 6 == 262_144
    preguntas = 0
    list(reinas(10))
    assert preguntas == 348_150
