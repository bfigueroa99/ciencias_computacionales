def ordenar_insercion(datos, clave=lambda x: x):
    """Ordena por inserción (insertion sort). Devuelve una lista nueva.

    Tiempo: O(n^2) en el peor caso; O(n) si ya está casi ordenada.
    Es el que conviene para listas pequeñas. Estable.
    """
    lista = list(datos)
    for i in range(1, len(lista)):
        actual = lista[i]
        j = i - 1
        # Corre a la derecha los mayores que 'actual' para abrirle hueco.
        while j >= 0 and clave(lista[j]) > clave(actual):
            lista[j + 1] = lista[j]
            j -= 1
        lista[j + 1] = actual
    return lista
