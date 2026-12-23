class Nodo:
    def __init__(self, dato):
        self.dato = dato
        self.izquierda = None  # los menores
        self.derecha = None  # los mayores


class ArbolBusqueda:
    """Árbol binario de búsqueda, sin repetidos.

    Buscar, insertar y borrar cuestan O(h), con h la altura del árbol.
    """

    def __init__(self, datos=()):
        self.raiz = None
        for dato in datos:
            self.insertar(dato)

    def __contains__(self, dato):  # dato in arbol
        nodo = self.raiz
        while nodo is not None and nodo.dato != dato:
            nodo = nodo.izquierda if dato < nodo.dato else nodo.derecha
        return nodo is not None

    def insertar(self, dato):
        self.raiz = self._insertar(self.raiz, dato)

    def _insertar(self, nodo, dato):  # devuelve la raíz del subárbol
        if nodo is None:
            return Nodo(dato)
        if dato < nodo.dato:
            nodo.izquierda = self._insertar(nodo.izquierda, dato)
        elif dato > nodo.dato:
            nodo.derecha = self._insertar(nodo.derecha, dato)
        return nodo

    def borrar(self, dato):  # si no está, no pasa nada
        self.raiz = self._borrar(self.raiz, dato)

    def _borrar(self, nodo, dato):
        if nodo is None:
            return None
        if dato < nodo.dato:
            nodo.izquierda = self._borrar(nodo.izquierda, dato)
        elif dato > nodo.dato:
            nodo.derecha = self._borrar(nodo.derecha, dato)
        elif nodo.izquierda is None:
            return nodo.derecha
        elif nodo.derecha is None:
            return nodo.izquierda
        else:  # dos hijos: sube el menor de los mayores
            siguiente = nodo.derecha
            while siguiente.izquierda is not None:
                siguiente = siguiente.izquierda
            nodo.dato = siguiente.dato
            nodo.derecha = self._borrar(nodo.derecha, siguiente.dato)
        return nodo

    def __iter__(self):  # en orden: de menor a mayor, O(n)
        pendientes = []
        nodo = self.raiz
        while pendientes or nodo is not None:
            while nodo is not None:  # baja por la izquierda
                pendientes.append(nodo)
                nodo = nodo.izquierda
            nodo = pendientes.pop()
            yield nodo.dato
            nodo = nodo.derecha

    def altura(self):  # aristas del camino más largo; -1 si está vacío
        return self._altura(self.raiz)

    def _altura(self, nodo):
        if nodo is None:
            return -1
        return 1 + max(self._altura(nodo.izquierda), self._altura(nodo.derecha))
