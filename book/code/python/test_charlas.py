import itertools
import random

import pytest
from charlas import CHARLAS, elegir


def _caben(charlas):
    return all(a[2] <= b[1] or b[2] <= a[1] for a, b in itertools.combinations(charlas, 2))


def _la_mayor_cantidad(charlas):
    """Probando todos los grupos."""
    return max(n for n in range(len(charlas) + 1) if any(map(_caben, itertools.combinations(charlas, n))))


def _voraz(charlas, criterio):
    """Toma, en el orden del criterio, cada charla que quepa con las ya tomadas."""
    tomadas = []
    for charla in sorted(charlas, key=criterio):
        if _caben([*tomadas, charla]):
            tomadas.append(charla)
    return [nombre for nombre, _, _ in tomadas]


def test_contra_probar_todos_los_grupos():
    azar = random.Random(84)
    for _ in range(300):
        charlas = []
        for i in range(azar.randint(0, 7)):
            parte = azar.randint(0, 10)
            charlas.append((i, parte, parte + azar.randint(1, 6)))
        elegidas = elegir(charlas)
        assert _caben([charlas[i] for i in elegidas]) and len(elegidas) == _la_mayor_cantidad(charlas), charlas


def test_no_cambia_la_lista_y_vacia():
    copia = list(CHARLAS)
    elegir(CHARLAS)
    assert CHARLAS == copia and elegir([]) == []


def test_lo_que_dice_el_libro():
    assert elegir(CHARLAS) == ["Bases", "Clima", "Escuela"] and _la_mayor_cantidad(CHARLAS) == 3
    assert _voraz(CHARLAS, lambda c: c[1]) == ["Arte", "Escuela"]  # la que parte antes
    assert _voraz(CHARLAS, lambda c: c[2] - c[1]) == ["Bases", "Datos"]  # la más corta


def test_con_publico_distinto_la_receta_no_sirve():
    # el ejemplo del libro: 100 personas quieren Arte y 10 cada una de las demás
    publico = {nombre: 100 if nombre == "Arte" else 10 for nombre, _, _ in CHARLAS}
    assert sum(publico[n] for n in elegir(CHARLAS)) == 30 < publico["Arte"]


@pytest.mark.parametrize("charlas, elegidas", [
    ([("a", 1, 2), ("b", 2, 3)], ["a", "b"]),  # justo cuando termina la otra
    ([("a", 1, 3), ("b", 2, 4)], ["a"]),
    ([("a", 0, 1)], ["a"]),
    ([("a", 1, 2), ("b", 1, 2)], ["a"]),
])
def test_bordes(charlas, elegidas):
    assert elegir(charlas) == elegidas
