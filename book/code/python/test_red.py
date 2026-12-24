"""Pruebas de red.py: el árbol más barato contra todos los posibles."""
import itertools
import math
import random

from dijkstra import MINUTOS, dijkstra
from red import Conjuntos, red_mas_barata


def _grafo(nodos, tramos):
    grafo = {n: {} for n in nodos}
    for largo, a, b in tramos:
        grafo[a][b] = grafo[b][a] = largo
    return grafo


def _alcanza(grafo, origen):
    return set(dijkstra({n: dict.fromkeys(v, 0) for n, v in grafo.items()}, origen)[0])


def test_el_ejemplo_del_libro():
    red = red_mas_barata(MINUTOS)
    assert red == [(1, "Plaza", "Puerto"), (2, "Museo", "Puerto"), (3, "Estadio", "Parque"), (5, "Museo", "Parque")]
    assert sum(largo for largo, _, _ in red) == 11


def test_no_hay_otro_arbol_mas_barato():
    rng = random.Random(76)
    for _ in range(120):
        nodos = range(rng.randint(1, 5))
        tramos = [(rng.randint(-3, 9), a, b) for a, b in itertools.combinations(nodos, 2) if rng.random() < 0.7]
        grafo = _grafo(nodos, tramos)
        red = red_mas_barata(grafo)
        assert set(red) <= set(tramos)
        partes = {frozenset(_alcanza(grafo, n)) for n in nodos}
        assert len(red) == len(nodos) - len(partes)  # sin vueltas, ni un tramo de más
        posibles = [
            sum(largo for largo, _, _ in otra)
            for otra in itertools.combinations(tramos, len(red))
            if {frozenset(_alcanza(_grafo(nodos, otra), n)) for n in nodos} == partes
        ]
        assert sum(largo for largo, _, _ in red) == min(posibles)


def test_no_es_el_camino_mas_corto():
    triangulo = _grafo("ABC", [(2, "A", "B"), (2, "B", "C"), (3, "A", "C")])
    assert red_mas_barata(triangulo) == [(2, "A", "B"), (2, "B", "C")]
    assert dijkstra(triangulo, "A")[0]["C"] == 3  # por la red son 4


def test_si_no_esta_conectado_da_una_red_por_parte():
    assert red_mas_barata(_grafo("ABCD", [(5, "A", "B"), (7, "C", "D")])) == [(5, "A", "B"), (7, "C", "D")]
    assert red_mas_barata({}) == [] == red_mas_barata({"A": {}})


def test_unir_dice_si_ya_estaban_juntos():
    grupos = Conjuntos("abcd")
    assert grupos.unir("a", "b") and grupos.unir("c", "d")
    assert grupos.representante("a") == grupos.representante("b") != grupos.representante("c")
    assert grupos.unir("b", "d")
    assert not grupos.unir("a", "c")
    assert len({grupos.representante(x) for x in "abcd"}) == 1


def test_nadie_queda_a_mas_de_log_n_pasos_de_su_representante():
    def pasos(grupos, cosa):
        n = 0
        while grupos._apunta[cosa] != cosa:
            cosa = grupos._apunta[cosa]
            n += 1
        return n

    n = 256
    for al_reves in (False, True):
        en_fila = Conjuntos(range(n))
        for i in range(1, n):
            en_fila.unir(*((i - 1, i) if al_reves else (i, i - 1)))
        assert max(pasos(en_fila, i) for i in range(n)) == 1
    de_a_pares = Conjuntos(range(n))
    salto = 1
    while salto < n:  # siempre dos grupos iguales: lo peor que puede pasar
        for i in range(0, n, 2 * salto):
            de_a_pares.unir(i, i + salto)
        salto *= 2
    assert max(pasos(de_a_pares, i) for i in range(n)) == math.log2(n)
