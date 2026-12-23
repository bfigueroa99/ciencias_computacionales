from itertools import islice


def contar(desde=0):
    """Los enteros desde uno dado, sin fin: se calcula solo el que piden."""
    n = desde
    while True:
        yield n
        n += 1


def notas(lineas):
    """La nota de cada línea que trae una, a medida que se leen."""
    for linea in lineas:
        if linea.strip():
            yield float(linea)


def promedio(valores):
    """Recorre una sola vez y no guarda los valores: O(1) de memoria."""
    suma = cantidad = 0
    for valor in valores:
        suma += valor
        cantidad += 1
    if cantidad == 0:
        raise ValueError("promedio de nada")
    return suma / cantidad


def lotes(valores, largo):
    """Parte cualquier recorrido en listas de a lo más largo elementos."""
    if largo < 1:  # al ser un generador, reclama al pedir el primer lote
        raise ValueError(f"largo inválido: {largo}")
    recorrido = iter(valores)
    while lote := list(islice(recorrido, largo)):  # := asigna y prueba a la vez
        yield lote


def hojas(arbol):
    """Las hojas de una lista con listas adentro, de izquierda a derecha."""
    for rama in arbol:
        if isinstance(rama, list):
            yield from hojas(rama)  # entrega uno a uno lo que entregue la otra
        else:
            yield rama
