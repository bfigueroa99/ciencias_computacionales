"""Búsqueda lineal y binaria.

Cada una devuelve (posición, miradas): la posición de x, o -1 si
no está, y cuántos elementos tuvo que mirar.
"""


def busqueda_lineal(datos, x):
    """Mira de izquierda a derecha: O(n).

    Sirve con datos en cualquier orden.
    """
    for i, valor in enumerate(datos):
        if valor == x:
            return i, i + 1
    return -1, len(datos)


def busqueda_binaria(datos, x):
    """Parte a la mitad lo que queda: O(log n).

    Exige datos ordenados. Con repetidos, da alguna de sus posiciones.
    """
    izq, der = 0, len(datos) - 1
    miradas = 0
    while izq <= der:
        medio = (izq + der) // 2
        miradas += 1
        if datos[medio] == x:
            return medio, miradas
        if datos[medio] < x:
            izq = medio + 1
        else:
            der = medio - 1
    return -1, miradas
