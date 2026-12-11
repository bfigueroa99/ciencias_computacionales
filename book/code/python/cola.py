from collections import deque


class Cola:
    """Cola (queue): el primero en entrar es el primero en salir (FIFO).

    Usa collections.deque, que agrega y saca por ambos extremos en O(1).
    Con una lista, lista.pop(0) costaría O(n): corre todos los demás elementos.
    """

    def __init__(self):
        self._datos = deque()

    def encolar(self, elemento):  # enqueue
        self._datos.append(elemento)

    def desencolar(self):  # dequeue
        if self.esta_vacia():
            raise IndexError("desencolar de una cola vacía")
        return self._datos.popleft()

    def frente(self):  # mira el próximo en salir sin sacarlo
        if self.esta_vacia():
            raise IndexError("frente de una cola vacía")
        return self._datos[0]

    def esta_vacia(self):
        return not self._datos

    def __len__(self):
        return len(self._datos)
