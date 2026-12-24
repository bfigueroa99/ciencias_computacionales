from collections import deque

# E: entrada, S: salida, #: muro, .: se puede pasar
MAPA = [
    "E.#....",
    "..#.##.",
    "#...#..",
    "..#...#",
    ".#..#.S",
]


def vecinos(mapa, lugar):
    """Los lugares a un paso (arriba, abajo, izquierda y derecha) que no son muro."""
    fila, columna = lugar
    for baja, avanza in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        f, c = fila + baja, columna + avanza
        if 0 <= f < len(mapa) and 0 <= c < len(mapa[f]) and mapa[f][c] != "#":
            yield f, c


def buscar(mapa, letra):
    """La (fila, columna) donde está una letra."""
    for fila, texto in enumerate(mapa):
        if letra in texto:
            return fila, texto.index(letra)
    raise ValueError(f"no hay una {letra} en el mapa")


def pasos_desde(mapa, origen):
    """En anchura: cuántos pasos hay hasta cada lugar al que se llega."""
    pasos = {origen: 0}
    cola = deque([origen])
    while cola:
        lugar = cola.popleft()
        for vecino in vecinos(mapa, lugar):
            if vecino not in pasos:
                pasos[vecino] = pasos[lugar] + 1
                cola.append(vecino)
    return pasos


def salir(mapa):
    """Los lugares de un camino más corto de E a S, o None si no hay salida."""
    entrada, salida = buscar(mapa, "E"), buscar(mapa, "S")
    pasos = pasos_desde(mapa, entrada)
    if salida not in pasos:
        return None
    camino = [salida]
    while camino[-1] != entrada:  # de vuelta, siempre a uno que esté un paso antes
        antes = pasos[camino[-1]] - 1
        camino.append(next(v for v in vecinos(mapa, camino[-1]) if pasos[v] == antes))
    return camino[::-1]
