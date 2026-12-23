"""Pruebas de book/code/python/dijkstra.py contra Bellman-Ford y contra el recorrido en anchura."""
import random
import re
from pathlib import Path

from dijkstra import MINUTOS, camino, dijkstra
from grafos import METRO, distancias


def _al_azar(rng, n):
    return {a: {b: rng.randint(0, 9) for b in range(n) if b != a and rng.random() < 0.3} for a in range(n)}


def _bellman_ford(grafo, origen):
    d = {origen: 0}
    for _ in grafo:
        for a in grafo:
            for b, largo in grafo[a].items():
                if a in d and d[a] + largo < d.get(b, float("inf")):
                    d[b] = d[a] + largo
    return d


def test_el_metro_del_libro():
    distancia, anterior = dijkstra(MINUTOS, "Plaza")
    assert distancia == {"Plaza": 0, "Puerto": 1, "Museo": 3, "Parque": 8, "Estadio": 11}
    assert camino(anterior, "Museo") == ["Plaza", "Puerto", "Museo"]  # tres paradas, y no dos
    assert camino(anterior, "Estadio") == ["Plaza", "Puerto", "Museo", "Parque", "Estadio"]
    assert camino(anterior, "Luna") is None


def test_la_figura_es_el_metro_del_ejemplo():
    texto = (Path(__file__).parents[2] / "chapters" / "algoritmos.tex").read_text(encoding="utf-8")
    figura = next(f for f in re.findall(r"\\begin\{figure\}.*?\\end\{figure\}", texto, re.S) if "fig:minutos" in f)
    assert {a for a, b in re.findall(r"\\node\[nodo\] \((\w+)\) at \([^)]*\) \{(\w+)\}", figura) if a == b} == set(MINUTOS)
    tramos = {(a, b): int(m) for a, b, m in re.findall(r"(\w+)/(\w+)/(\d+)", figura)}
    assert tramos | {(b, a): m for (a, b), m in tramos.items()} == {
        (a, b): m for a in MINUTOS for b, m in MINUTOS[a].items()}
    # Los tramos gruesos son el camino que da el código, y suman lo que dice la leyenda.
    gruesos, grosor = re.search(r"\{([^{}]*)\}\s*\\draw\[arista, line width=([\d.]+)pt", figura).groups()
    assert float(grosor) >= 1.2  # los demás van a 0.4pt
    distancia, anterior = dijkstra(MINUTOS, "Plaza")
    paradas = camino(anterior, "Estadio")
    assert re.findall(r"(\w+)/(\w+)/", gruesos) == list(zip(paradas, paradas[1:]))
    assert f"son {distancia['Estadio']} minutos" in " ".join(figura.split())


def test_el_metro_es_de_ida_y_vuelta():
    assert all(MINUTOS[b][a] == largo for a in MINUTOS for b, largo in MINUTOS[a].items())


def test_contra_bellman_ford():
    rng = random.Random(56)
    for _ in range(200):
        g = _al_azar(rng, rng.randint(1, 9))
        distancia, anterior = dijkstra(g, 0)
        assert distancia == _bellman_ford(g, 0)
        for destino, largo in distancia.items():
            paradas = camino(anterior, destino)
            assert (paradas[0], paradas[-1]) == (0, destino)
            assert sum(g[a][b] for a, b in zip(paradas, paradas[1:])) == largo


def test_con_todos_los_largos_en_1_es_el_recorrido_en_anchura():
    unos = {nodo: {vecino: 1 for vecino in vecinos} for nodo, vecinos in METRO.items()}
    assert dijkstra(unos, "Plaza")[0] == distancias(METRO, "Plaza")


def test_un_largo_negativo_lo_engana():
    g = {"A": {"B": 2, "C": 3}, "B": {"D": 1}, "C": {"B": -2}, "D": {}}
    assert dijkstra(g, "A")[0]["D"] == 3  # la respuesta correcta es 2: A, C, B, D
    assert _bellman_ford(g, "A")["D"] == 2
