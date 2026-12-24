class Nodo:
    def __init__(self):
        self.hijos = {}  # letra -> Nodo
        self.termina = False  # aquí se completa una palabra


class Prefijos:
    """Palabras letra por letra: las que empiezan igual comparten el camino."""

    def __init__(self, palabras=()):
        self.raiz = Nodo()
        for palabra in palabras:
            self.agregar(palabra)

    def agregar(self, palabra):
        nodo = self.raiz
        for letra in palabra:
            if letra not in nodo.hijos:
                nodo.hijos[letra] = Nodo()
            nodo = nodo.hijos[letra]
        nodo.termina = True

    def _bajar(self, texto):
        """El nodo donde termina el texto, o None si el camino se corta antes."""
        nodo = self.raiz
        for letra in texto:
            if letra not in nodo.hijos:
                return None
            nodo = nodo.hijos[letra]
        return nodo

    def __contains__(self, palabra):  # palabra in prefijos
        nodo = self._bajar(palabra)
        return nodo is not None and nodo.termina

    def completar(self, prefijo):
        """Entrega, en orden, las palabras que empiezan con el prefijo."""
        inicio = self._bajar(prefijo)
        pendientes = [] if inicio is None else [(prefijo, inicio)]
        while pendientes:
            palabra, nodo = pendientes.pop()
            if nodo.termina:
                yield palabra
            for letra in sorted(nodo.hijos, reverse=True):  # la primera, arriba
                pendientes.append((palabra + letra, nodo.hijos[letra]))
