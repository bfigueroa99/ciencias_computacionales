class Nodo:
    """Un elemento y la referencia al nodo que sigue (None si es el último)."""

    def __init__(self, dato, siguiente=None):
        self.dato = dato
        self.siguiente = siguiente


class ListaEnlazada:
    """Lista enlazada simple: solo guarda dónde está el primer nodo (la cabeza)."""

    def __init__(self, datos=()):
        self.cabeza = None
        for dato in reversed(list(datos)):  # al revés: cada uno queda primero
            self.agregar_al_principio(dato)

    def agregar_al_principio(self, dato):  # O(1)
        self.cabeza = Nodo(dato, self.cabeza)

    def sacar_del_principio(self):  # O(1)
        if self.cabeza is None:
            raise IndexError("sacar de una lista vacía")
        dato = self.cabeza.dato
        self.cabeza = self.cabeza.siguiente
        return dato

    def __iter__(self):  # recorrerla entera: O(n)
        nodo = self.cabeza
        while nodo is not None:
            yield nodo.dato
            nodo = nodo.siguiente

    def invertir(self):  # O(n), sin crear nodos nuevos
        anterior = None
        nodo = self.cabeza
        while nodo is not None:
            siguiente = nodo.siguiente  # se guarda antes de pisarlo
            nodo.siguiente = anterior
            anterior = nodo
            nodo = siguiente
        self.cabeza = anterior


def insertar_despues(nodo, dato):  # O(1): no mira el resto de la lista
    nodo.siguiente = Nodo(dato, nodo.siguiente)
