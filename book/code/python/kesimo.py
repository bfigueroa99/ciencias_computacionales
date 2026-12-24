import random

from rapido import _partir


def k_esimo(datos, k, clave=lambda x: x):
    """El que quedaría en la posición k si se ordenara (quickselect).

    Tiempo: O(n) en promedio, O(n^2) con muy mala suerte.
    """
    lista = list(datos)
    if not 0 <= k < len(lista):
        raise IndexError("no hay un elemento en esa posición")
    inicio, fin = 0, len(lista)
    while True:
        pivote = clave(lista[random.randrange(inicio, fin)])
        desde, hasta = _partir(lista, inicio, fin, clave, pivote)
        if k < desde:
            fin = desde  # está entre los menores
        elif k >= hasta:
            inicio = hasta  # está entre los mayores
        else:
            return lista[k]
