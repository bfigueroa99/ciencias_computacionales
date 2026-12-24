from collections import deque

# Lista de adyacencia: cada nodo con sus vecinos (un metro chico, inventado)
METRO = {
    "Plaza": ["Museo", "Puerto"],
    "Museo": ["Plaza", "Parque"],
    "Puerto": ["Plaza", "Parque", "Faro"],
    "Parque": ["Museo", "Puerto", "Estadio"],
    "Faro": ["Puerto"],
    "Estadio": ["Parque"],
    "Isla": [],
}


def distancias(grafo, origen):
    """En anchura (BFS): cuántas aristas hay hasta cada nodo alcanzable."""
    distancia = {origen: 0}  # hace también de «ya visto»
    cola = deque([origen])
    while cola:
        nodo = cola.popleft()
        for vecino in grafo[nodo]:
            if vecino not in distancia:
                distancia[vecino] = distancia[nodo] + 1
                cola.append(vecino)
    return distancia


def camino_con_menos_aristas(grafo, origen, destino):
    """Un camino con la menor cantidad de aristas, o None si no hay.

    El origen tiene que estar en el grafo: si no, KeyError, como en las otras dos.
    """
    if origen not in grafo:
        raise KeyError(origen)
    anterior = {origen: None}  # desde dónde se llegó a cada nodo
    cola = deque([origen])
    while cola and destino not in anterior:
        nodo = cola.popleft()
        for vecino in grafo[nodo]:
            if vecino not in anterior:
                anterior[vecino] = nodo
                cola.append(vecino)
    if destino not in anterior:
        return None
    camino = []
    nodo = destino
    while nodo is not None:  # se arma desde el final hacia el origen
        camino.append(nodo)
        nodo = anterior[nodo]
    camino.reverse()
    return camino


def en_profundidad(grafo, origen):
    """En profundidad (DFS): los alcanzables, en el orden en que se visitan."""
    orden = []
    visitados = set()
    pila = [origen]
    while pila:
        nodo = pila.pop()
        if nodo not in visitados:  # puede haber entrado varias veces
            visitados.add(nodo)
            orden.append(nodo)
            pila.extend(reversed(grafo[nodo]))  # sale primero el primer vecino
    return orden
