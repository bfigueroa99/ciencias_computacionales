class Monticulo:
    """Montículo de mínimos: el menor siempre está en la posición 0.

    Es un árbol guardado en una lista: los hijos del nodo i están en 2i + 1 y 2i + 2.
    """

    def __init__(self, datos=()):
        self._datos = list(datos)
        for i in reversed(range(len(self._datos) // 2)):  # los que tienen hijos
            self._hundir(i)  # en total, O(n)

    def __len__(self):
        return len(self._datos)

    def menor(self):  # mira sin sacar: O(1)
        if not self._datos:
            raise IndexError("el menor de un montículo vacío")
        return self._datos[0]

    def poner(self, dato):  # O(log n)
        self._datos.append(dato)
        self._subir(len(self._datos) - 1)

    def sacar(self):  # saca el menor: O(log n)
        menor = self.menor()
        ultimo = self._datos.pop()
        if self._datos:
            self._datos[0] = ultimo
            self._hundir(0)
        return menor

    def _subir(self, i):
        while i > 0:
            padre = (i - 1) // 2
            if self._datos[padre] <= self._datos[i]:
                break
            self._cambiar(i, padre)
            i = padre

    def _hundir(self, i):
        while 2 * i + 1 < len(self._datos):  # mientras tenga un hijo
            hijo, otro = 2 * i + 1, 2 * i + 2
            if otro < len(self._datos) and self._datos[otro] < self._datos[hijo]:
                hijo = otro  # el menor de los dos
            if self._datos[i] <= self._datos[hijo]:
                break
            self._cambiar(i, hijo)
            i = hijo

    def _cambiar(self, i, j):
        self._datos[i], self._datos[j] = self._datos[j], self._datos[i]


def ordenar_monticulo(datos):
    """Ordena con un montículo (heapsort). Devuelve una lista nueva: O(n log n)."""
    monticulo = Monticulo(datos)
    return [monticulo.sacar() for _ in range(len(monticulo))]


def los_k_mayores(datos, k):
    """Los k mayores, de menor a mayor, guardando solo k a la vez: O(n log k)."""
    guardados = Monticulo()
    for dato in datos:
        guardados.poner(dato)
        if len(guardados) > k:
            guardados.sacar()  # el menor ya no está entre los k mayores
    return [guardados.sacar() for _ in range(len(guardados))]
