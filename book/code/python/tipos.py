"""Tipos de datos de Python.

Los ejemplos del capítulo; los comprueba test_tipos.py.
"""
import math


def casi_iguales(a, b, abs_tol=0.0):
    """Compara dos float con tolerancia relativa y, si se le da, absoluta.

    0.1 + 0.2 no da exactamente 0.3. Para comparar con 0 la tolerancia
    relativa no alcanza: hay que darle una absoluta (abs_tol).
    """
    return math.isclose(a, b, abs_tol=abs_tol)


def agregar_sin_tocar(lista, elemento):
    """Devuelve una lista nueva con el elemento al final.

    La original no cambia.
    """
    return [*lista, elemento]  # * pone aquí los de lista, uno por uno


def agregar_en_el_lugar(lista, elemento):
    """Modifica la lista que recibe.

    Quien la pasó ve el cambio: es el mismo objeto.
    """
    lista.append(elemento)


def sin_repetidos(valores):
    """Quita repetidos y conserva el orden de la primera aparición.

    Un dict guarda sus claves en orden de inserción y no las repite.
    """
    return list(dict.fromkeys(valores))
