"""Aplanar listas anidadas: con recursión y con una pila explícita.

[1, [2, [3]], 4] -> [1, 2, 3, 4]. Las dos versiones dan lo mismo; la
recursiva usa la pila de llamadas de Python, que tiene un límite.
"""
from pila import Pila


def aplanar_recursivo(datos):
    """Cada sublista se aplana llamándose a sí misma: una llamada por lista.

    Agrega todo a un solo resultado, sin copiar sublistas: O(n).
    Solo se abren las listas; tuplas y textos quedan como elementos.
    """
    resultado = []

    def agregar(lista):
        for x in lista:
            if isinstance(x, list):
                agregar(x)  # caso recursivo: una llamada más en la pila
            else:
                resultado.append(x)  # caso base: un elemento suelto

    agregar(datos)
    return resultado


def aplanar_con_pila(datos):
    """La misma idea con una Pila propia: no depende del límite de Python.

    Se apilan los elementos al revés para que salga primero el primero.
    """
    resultado = []
    pendientes = Pila()
    for x in reversed(datos):
        pendientes.apilar(x)
    while not pendientes.esta_vacia():
        x = pendientes.desapilar()
        if isinstance(x, list):
            for y in reversed(x):
                pendientes.apilar(y)
        else:
            resultado.append(x)
    return resultado
