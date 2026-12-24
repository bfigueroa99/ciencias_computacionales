"""Pruebas de laberinto.py contra una búsqueda que prueba todos los caminos."""
import random

import pytest
from grafos import distancias
from laberinto import MAPA, buscar, pasos_desde, salir, vecinos


def _probando_todo(mapa, lugar, salida, vistos=()):
    """El largo del camino más corto, siguiendo cada camino que no se repite. None si no hay."""
    if lugar == salida:
        return 0
    largos = [_probando_todo(mapa, v, salida, (*vistos, lugar)) for v in vecinos(mapa, lugar) if v not in vistos]
    return min((n + 1 for n in largos if n is not None), default=None)


def _al_azar(rng, alto, ancho):
    letras = ["E", "S", *rng.choices("..#", k=alto * ancho - 2)]
    rng.shuffle(letras)
    return ["".join(letras[i * ancho:(i + 1) * ancho]) for i in range(alto)]


def test_contra_probarlo_todo():
    rng = random.Random(92)
    con_salida = 0
    for _ in range(150):
        mapa = _al_azar(rng, 4, 3)
        camino = salir(mapa)
        corto = _probando_todo(mapa, buscar(mapa, "E"), buscar(mapa, "S"))
        if camino is None:
            assert corto is None
            continue
        con_salida += 1
        assert len(camino) - 1 == corto
        assert (camino[0], camino[-1]) == (buscar(mapa, "E"), buscar(mapa, "S"))
        assert all(b in vecinos(mapa, a) for a, b in zip(camino, camino[1:]))
    assert 20 < con_salida < 130  # hubo de los dos casos


def test_es_el_mismo_recorrido_que_con_el_grafo_escrito():
    libres = [(f, c) for f, fila in enumerate(MAPA) for c, letra in enumerate(fila) if letra != "#"]
    escrito = {lugar: list(vecinos(MAPA, lugar)) for lugar in libres}
    assert pasos_desde(MAPA, (0, 0)) == distancias(escrito, (0, 0))


def test_el_ejemplo_del_libro():
    assert len(salir(MAPA)) - 1 == 10
    assert set(vecinos(MAPA, (0, 0))) == {(0, 1), (1, 0)}  # la esquina: no se sale del mapa


@pytest.mark.parametrize("mapa, camino", [
    (["ES"], [(0, 0), (0, 1)]),
    (["E#S"], None),
    (["E.", "#S"], [(0, 0), (0, 1), (1, 1)]),
    (["E#", "#S"], None),  # en diagonal no se pasa
])
def test_bordes(mapa, camino):
    assert salir(mapa) == camino


def test_sin_entrada_o_sin_salida_es_un_error():
    for mapa in (["..S"], ["E.."]):
        with pytest.raises(ValueError):
            salir(mapa)
