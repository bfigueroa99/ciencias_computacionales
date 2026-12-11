class Pila:
    """Pila (stack): el último en entrar es el primero en salir (LIFO).

    Usa una lista de Python: append() y pop() al final cuestan O(1) amortizado.
    """

    def __init__(self):
        self._datos = []

    def apilar(self, elemento):  # push
        self._datos.append(elemento)

    def desapilar(self):  # pop
        if self.esta_vacia():
            raise IndexError("desapilar de una pila vacía")
        return self._datos.pop()

    def cima(self):  # peek / top: mira sin sacar
        if self.esta_vacia():
            raise IndexError("cima de una pila vacía")
        return self._datos[-1]

    def esta_vacia(self):
        return not self._datos

    def __len__(self):
        return len(self._datos)


def parentesis_balanceados(texto):
    """Uso típico de una pila: ¿cada (, [ y { se cierra en el orden correcto?"""
    pares = {")": "(", "]": "[", "}": "{"}
    pila = Pila()
    for caracter in texto:
        if caracter in "([{":
            pila.apilar(caracter)
        elif caracter in pares:
            abierto = None if pila.esta_vacia() else pila.desapilar()
            if abierto != pares[caracter]:  # cierra sin abrir, o cierra otro tipo
                return False
    return pila.esta_vacia()  # si sobra alguno abierto, no está balanceado
