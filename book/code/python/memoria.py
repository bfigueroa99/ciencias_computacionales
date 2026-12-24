import tracemalloc


def capicua_copia(lista):
    """Se lee igual al revés, con una copia dada vuelta: O(n) de memoria."""
    return lista == lista[::-1]


def capicua_indices(lista):
    """Lo mismo con dos índices que se acercan: O(1)."""
    i, j = 0, len(lista) - 1
    while i < j and lista[i] == lista[j]:
        i, j = i + 1, j - 1
    return i >= j


def capicua_recursiva(lista):
    """Compara las puntas y se llama con el resto, que es otra copia: O(n^2).

    Con unos 2000 elementos pasa el tope de llamadas: RecursionError.
    """
    if len(lista) < 2:
        return True
    return lista[0] == lista[-1] and capicua_recursiva(lista[1:-1])


def pico(funcion, *datos):
    """Cuántos bytes llega a tener pedidos a la vez, sin contar los datos.

    Enciende y apaga tracemalloc: no sirve si ya estaba encendido.
    """
    tracemalloc.start()
    try:
        funcion(*datos)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
