"""Búsqueda binaria de una frontera: dónde empieza a cumplirse algo."""


def primera_que_cumple(n, cumple):
    """El menor i de 0 a n - 1 con cumple(i), o n si ninguno: O(log n) preguntas.

    Exige que, desde el primero que cumple, cumplan todos los que siguen.
    """
    izq, der = 0, n
    while izq < der:  # antes de izq ninguno cumple; desde der, todos
        medio = (izq + der) // 2
        if cumple(medio):
            der = medio  # medio puede ser la respuesta: no se descarta
        else:
            izq = medio + 1
    return izq


def primera_posicion(datos, x):
    """Donde empieza x en una lista ordenada (o donde habría que insertarlo)."""
    return primera_que_cumple(len(datos), lambda i: datos[i] >= x)


def cuantas_veces(datos, x):
    """Cuántas veces está x en una lista ordenada, sin contarlas una por una."""
    despues = primera_que_cumple(len(datos), lambda i: datos[i] > x)
    return despues - primera_posicion(datos, x)


def raiz_entera(n):
    """El mayor r con r * r <= n, para n >= 0. No hay lista: se busca un número."""
    return primera_que_cumple(n + 2, lambda r: r * r > n) - 1
