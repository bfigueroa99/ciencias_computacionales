"""Contar inversiones en O(n log n) con el ordenamiento por mezcla.

Una inversión es un par i < j con clave(datos[i]) > clave(datos[j]):
la burbuja hace un intercambio por cada una. Contarlas de a pares
cuesta O(n^2); la mezcla las cuenta mientras ordena.
"""


def contar_inversiones(datos, clave=lambda x: x):
    """Devuelve (lista ordenada, cantidad de inversiones). Estable."""
    lista = list(datos)
    if len(lista) <= 1:
        return lista, 0
    medio = len(lista) // 2
    izquierda, inv_izq = contar_inversiones(lista[:medio], clave)
    derecha, inv_der = contar_inversiones(lista[medio:], clave)
    resultado = []
    cruzadas = 0  # inversiones con un elemento en cada mitad
    i = j = 0
    while i < len(izquierda) and j < len(derecha):
        # '<=': en un empate sale el de la izquierda: es estable y
        # dos iguales no cuentan como inversión.
        if clave(izquierda[i]) <= clave(derecha[j]):
            resultado.append(izquierda[i])
            i += 1
        else:
            # derecha[j] es menor que todo lo que queda a la izquierda:
            # forma una inversión con cada uno de esos elementos.
            cruzadas += len(izquierda) - i
            resultado.append(derecha[j])
            j += 1
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado, inv_izq + inv_der + cruzadas
