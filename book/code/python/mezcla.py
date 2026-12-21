def ordenar_mezcla(datos, clave=lambda x: x):
    """Ordena por mezcla (merge sort). Devuelve una lista nueva.

    Divide y vencerás: parte la lista en dos, ordena cada mitad y las mezcla.
    Tiempo: O(n log n) siempre. Espacio extra: O(n). Estable.
    """
    lista = list(datos)
    if len(lista) <= 1:
        return lista
    medio = len(lista) // 2
    izquierda = ordenar_mezcla(lista[:medio], clave)
    derecha = ordenar_mezcla(lista[medio:], clave)
    return _mezclar(izquierda, derecha, clave)


def _mezclar(izquierda, derecha, clave):
    resultado = []
    i = j = 0
    while i < len(izquierda) and j < len(derecha):
        # '<=' toma primero el de la izquierda en caso de empate: así es estable.
        if clave(izquierda[i]) <= clave(derecha[j]):
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1
    resultado.extend(izquierda[i:])  # lo que sobre ya está ordenado
    resultado.extend(derecha[j:])
    return resultado
