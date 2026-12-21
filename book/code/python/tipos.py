"""Tipos de datos de Python: los ejemplos del capítulo, comprobados por test_tipos.py."""
import math


def casi_iguales(a, b):
    """Compara dos float con tolerancia relativa: 0.1 + 0.2 no da exactamente 0.3."""
    return math.isclose(a, b)


def agregar_sin_tocar(lista, elemento):
    """Devuelve una lista nueva con el elemento al final; la original no cambia."""
    return [*lista, elemento]


def agregar_en_el_lugar(lista, elemento):
    """Modifica la lista que recibe: quien la pasó ve el cambio, porque es el mismo objeto."""
    lista.append(elemento)


def sin_repetidos(valores):
    """Quita repetidos y conserva el orden de la primera aparición.

    Un dict guarda sus claves en orden de inserción y no las repite.
    """
    return list(dict.fromkeys(valores))
