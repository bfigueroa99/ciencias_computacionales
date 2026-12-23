from math import factorial


def cota_de_comparaciones(n):
    """Con menos, nadie que solo compare ordena n datos en el peor caso."""
    k = 0
    while 2 ** k < factorial(n):  # faltan series de respuestas para tantos órdenes
        k += 1
    return k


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
