"""Conectar todo gastando lo menos posible (Kruskal), con conjuntos que se unen."""


class Conjuntos:
    """Grupos que solo se juntan. Cada cosa parte sola en el suyo."""

    def __init__(self, cosas):
        self._apunta = {cosa: cosa for cosa in cosas}  # a sí misma: es representante
        self._cuantos = {cosa: 1 for cosa in cosas}

    def representante(self, cosa):
        """El mismo para todos los de un grupo. O(log n)."""
        while self._apunta[cosa] != cosa:
            cosa = self._apunta[cosa]
        return cosa

    def unir(self, a, b):
        """Junta los grupos de a y de b. False si ya eran el mismo. O(log n)."""
        a, b = self.representante(a), self.representante(b)
        if a == b:
            return False
        if self._cuantos[a] < self._cuantos[b]:
            a, b = b, a
        self._apunta[b] = a  # el grupo chico cuelga del grande
        self._cuantos[a] += self._cuantos[b]
        return True


def red_mas_barata(grafo):
    """Los tramos (largo, a, b) del árbol que conecta todo con la menor suma.

    El grafo es no dirigido: cada tramo está anotado en sus dos nodos, que tienen
    que poder compararse, como los textos. O(V + E log V).
    """
    tramos = [(largo, a, b) for a in grafo for b, largo in grafo[a].items() if a < b]
    grupos = Conjuntos(grafo)
    elegidos = []
    for largo, a, b in sorted(tramos):
        if grupos.unir(a, b):  # si ya estaban conectados, el tramo sobra
            elegidos.append((largo, a, b))
    return elegidos
