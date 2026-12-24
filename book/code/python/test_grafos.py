"""Pruebas de book/code/python/grafos.py contra referencias lentas y simples."""
import random

import pytest
from grafos import METRO, camino_con_menos_aristas, distancias, en_profundidad


def _al_azar(rng, n, p):
    return {a: [b for b in range(n) if rng.random() < p] for a in range(n)}


def _distancias_lentas(grafo, origen):
    """Relaja todas las aristas n veces: otra forma de llegar a lo mismo."""
    d = {origen: 0}
    for _ in grafo:
        for a in grafo:
            for b in grafo[a]:
                if a in d and d[a] + 1 < d.get(b, len(grafo) + 1):
                    d[b] = d[a] + 1
    return d


def _dfs_recursivo(grafo, nodo, vistos):
    vistos.append(nodo)
    for vecino in grafo[nodo]:
        if vecino not in vistos:
            _dfs_recursivo(grafo, vecino, vistos)
    return vistos


def test_el_metro_del_libro():
    assert distancias(METRO, "Plaza") == {
        "Plaza": 0, "Museo": 1, "Puerto": 1, "Parque": 2, "Faro": 2, "Estadio": 3,
    }
    assert camino_con_menos_aristas(METRO, "Plaza", "Estadio") == ["Plaza", "Museo", "Parque", "Estadio"]
    assert camino_con_menos_aristas(METRO, "Plaza", "Isla") is None
    assert en_profundidad(METRO, "Plaza") == ["Plaza", "Museo", "Parque", "Puerto", "Faro", "Estadio"]


def test_el_metro_va_y_vuelve():
    assert all(a in METRO[b] for a in METRO for b in METRO[a])


def test_un_nodo_solo_y_un_lazo():
    for grafo in ({1: []}, {1: [1]}):
        assert distancias(grafo, 1) == {1: 0}
        assert camino_con_menos_aristas(grafo, 1, 1) == [1]
        assert en_profundidad(grafo, 1) == [1]


def test_un_origen_que_no_esta_es_un_error_en_las_tres():
    for buscar in (distancias, en_profundidad, lambda g, x: camino_con_menos_aristas(g, x, x),
                   lambda g, x: camino_con_menos_aristas(g, x, "Plaza")):
        with pytest.raises(KeyError, match="Luna"):
            buscar(METRO, "Luna")
    assert camino_con_menos_aristas(METRO, "Plaza", "Luna") is None


def test_un_grafo_dirigido_no_vuelve():
    grafo = {"a": ["b"], "b": []}
    assert camino_con_menos_aristas(grafo, "a", "b") == ["a", "b"]
    assert camino_con_menos_aristas(grafo, "b", "a") is None


@pytest.mark.parametrize("p", [0.05, 0.15, 0.5])
def test_al_azar(p):
    rng = random.Random(44)
    for _ in range(60):
        grafo = _al_azar(rng, rng.randint(1, 12), p)
        d = distancias(grafo, 0)
        assert d == _distancias_lentas(grafo, 0)
        assert en_profundidad(grafo, 0) == _dfs_recursivo(grafo, 0, [])
        for destino in grafo:
            camino = camino_con_menos_aristas(grafo, 0, destino)
            if destino not in d:
                assert camino is None
                continue
            assert (camino[0], camino[-1], len(camino) - 1) == (0, destino, d[destino])
            assert all(b in grafo[a] for a, b in zip(camino, camino[1:]))


def test_un_grafo_largo_no_agota_la_pila():
    n = 20_000
    grafo = {i: [i + 1] for i in range(n)} | {n: []}
    assert len(en_profundidad(grafo, 0)) == n + 1
    assert distancias(grafo, 0)[n] == n
