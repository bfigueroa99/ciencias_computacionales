class TablaHash:
    """Diccionario con encadenamiento: cada casilla guarda una lista de pares."""

    def __init__(self, capacidad=8):
        self._casillas = [[] for _ in range(capacidad)]
        self._largo = 0

    def _casilla(self, clave):  # la misma clave cae siempre en la misma casilla
        return self._casillas[hash(clave) % len(self._casillas)]

    def poner(self, clave, valor):  # O(1) en promedio
        casilla = self._casilla(clave)
        for i, (otra, _) in enumerate(casilla):
            if otra == clave:  # ya estaba: se reemplaza
                casilla[i] = (clave, valor)
                return
        casilla.append((clave, valor))
        self._largo += 1
        if self._largo > len(self._casillas):  # más pares que casillas
            self._agrandar()

    def obtener(self, clave):  # O(1) en promedio, O(n) si todas chocan
        for otra, valor in self._casilla(clave):
            if otra == clave:
                return valor
        raise KeyError(clave)

    def quitar(self, clave):
        casilla = self._casilla(clave)
        for i, (otra, _) in enumerate(casilla):
            if otra == clave:
                del casilla[i]
                self._largo -= 1
                return
        raise KeyError(clave)

    def _agrandar(self):  # al cambiar la capacidad, cada clave cambia de casilla
        pares = [par for casilla in self._casillas for par in casilla]
        self._casillas = [[] for _ in range(2 * len(self._casillas))]
        for clave, valor in pares:
            self._casilla(clave).append((clave, valor))

    def __len__(self):
        return self._largo


def suman(numeros, objetivo):
    """Posiciones de dos números que suman el objetivo, o None: O(n) promedio."""
    vistos = {}  # número -> posición
    for i, x in enumerate(numeros):
        if objetivo - x in vistos:
            return vistos[objetivo - x], i
        vistos[x] = i
    return None
