class ArregloDinamico:
    """Arreglo dinámico: la idea con que está hecha la list de Python.

    Guarda referencias a los elementos en un bloque de tamaño fijo (la
    capacidad). Cuando se llena, pide uno del doble y copia todo: esa copia
    cuesta O(n), pero pasa tan pocas veces que agregar cuesta O(1) amortizado.
    """

    def __init__(self):
        self.capacidad = 1
        self._bloque = [None] * self.capacidad  # hace de bloque de memoria fijo
        self._largo = 0
        self.copias = 0  # cuántos elementos se copiaron al agrandar

    def __len__(self):
        return self._largo

    def _indice(self, i):
        if i < 0:
            i += self._largo  # -1 es el último, como en una list
        if not 0 <= i < self._largo:
            raise IndexError("índice fuera del arreglo")
        return i

    def __getitem__(self, i):  # a[i]: O(1)
        return self._bloque[self._indice(i)]

    def __setitem__(self, i, valor):  # a[i] = valor: O(1)
        self._bloque[self._indice(i)] = valor

    def agregar(self, elemento):  # append: O(1) amortizado
        if self._largo == self.capacidad:
            self._agrandar()
        self._bloque[self._largo] = elemento
        self._largo += 1

    def sacar(self):  # pop() del final: O(1)
        if self._largo == 0:
            raise IndexError("sacar de un arreglo vacío")
        self._largo -= 1
        elemento = self._bloque[self._largo]
        self._bloque[self._largo] = None  # suelta la referencia
        return elemento

    def _agrandar(self):  # O(n), pero solo cuando se llena
        nuevo = [None] * (2 * self.capacidad)
        for i in range(self._largo):
            nuevo[i] = self._bloque[i]
        self.copias += self._largo
        self._bloque = nuevo
        self.capacidad *= 2
