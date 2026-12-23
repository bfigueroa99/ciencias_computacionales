"""El camino más corto cuando cada arista tiene un largo (Dijkstra)."""
import heapq

# Minutos entre estaciones: para cada nodo, {vecino: minutos}
MINUTOS = {
    "Plaza": {"Museo": 4, "Puerto": 1},
    "Museo": {"Plaza": 4, "Puerto": 2, "Parque": 5},
    "Puerto": {"Plaza": 1, "Museo": 2, "Parque": 8},
    "Parque": {"Museo": 5, "Puerto": 8, "Estadio": 3},
    "Estadio": {"Parque": 3},
}


def dijkstra(grafo, origen):
    """Largo del camino más corto a cada nodo alcanzable, y desde qué nodo se llega.

    Exige largos que no sean negativos. O((V + E) log V).
    """
    distancia = {origen: 0}
    anterior = {origen: None}
    cerrados = set()  # los que ya tienen su distancia final
    pendientes = [(0, origen)]
    while pendientes:
        recorrido, nodo = heapq.heappop(pendientes)  # el más cercano
        if nodo in cerrados:
            continue  # una anotación vieja, más larga
        cerrados.add(nodo)
        for vecino, largo in grafo[nodo].items():
            nueva = recorrido + largo
            if vecino not in distancia or nueva < distancia[vecino]:
                distancia[vecino] = nueva
                anterior[vecino] = nodo
                heapq.heappush(pendientes, (nueva, vecino))
    return distancia, anterior


def camino(anterior, destino):
    """El camino hasta destino, o None si no se llega."""
    if destino not in anterior:
        return None
    paradas = []
    while destino is not None:
        paradas.append(destino)
        destino = anterior[destino]
    return paradas[::-1]
