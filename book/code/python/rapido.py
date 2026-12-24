import random


def ordenar_rapido(datos, clave=lambda x: x):
    """Ordenamiento rápido (quicksort). Devuelve una lista nueva.

    Tiempo: O(n log n) en promedio, O(n^2) con muy mala suerte.
    Espacio extra, sin la copia: O(log n). No es estable.
    """
    lista = list(datos)
    _ordenar_tramo(lista, 0, len(lista), clave)
    return lista


def _ordenar_tramo(lista, inicio, fin, clave):
    """Ordena lista[inicio:fin] ahí mismo."""
    while fin - inicio > 1:
        pivote = clave(lista[random.randrange(inicio, fin)])
        desde, hasta = _partir(lista, inicio, fin, clave, pivote)
        # Llama para el lado corto y sigue en el ciclo con el largo.
        if desde - inicio < fin - hasta:
            _ordenar_tramo(lista, inicio, desde, clave)
            inicio = hasta
        else:
            _ordenar_tramo(lista, hasta, fin, clave)
            fin = desde


def _partir(lista, desde, hasta, clave, pivote):
    """Separa menores, iguales y mayores. Devuelve el tramo de los iguales."""
    i = desde
    while i < hasta:
        actual = clave(lista[i])
        if actual < pivote:
            lista[desde], lista[i] = lista[i], lista[desde]
            desde += 1
            i += 1
        elif actual > pivote:
            hasta -= 1  # lo que llega desde el final todavía no se mira: i no avanza
            lista[i], lista[hasta] = lista[hasta], lista[i]
        else:
            i += 1
    return desde, hasta
