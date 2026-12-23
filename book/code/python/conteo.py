from math import factorial


def minimo_de_comparaciones(n):
    """Con menos, nadie que solo compare puede ordenar siempre n datos."""
    # el menor k con 2^k >= n!: tantas respuestas distintas como órdenes posibles
    return (factorial(n) - 1).bit_length()


def ordenar_conteo(datos, tope, clave=lambda x: x):
    """Ordena sin comparar, contando (counting sort). Devuelve una lista nueva.

    Cada clave es un entero de 0 a tope. Tiempo y memoria: O(n + tope). Estable.
    """
    cuantos = [0] * (tope + 1)
    for x in datos:
        cuantos[clave(x)] += 1
    lugar = [0] * (tope + 1)  # dónde va el próximo de cada clave
    for k in range(1, tope + 1):
        lugar[k] = lugar[k - 1] + cuantos[k - 1]
    resultado = [None] * len(datos)
    for x in datos:  # en el orden de la entrada: así es estable
        resultado[lugar[clave(x)]] = x
        lugar[clave(x)] += 1
    return resultado
