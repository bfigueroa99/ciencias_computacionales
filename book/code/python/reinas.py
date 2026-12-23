def atacada(puestas, columna):
    """¿Alguna reina ya puesta ataca a esa columna de la fila que sigue?"""
    fila = len(puestas)
    return any(
        otra == columna or abs(otra - columna) == fila - f  # columna o diagonal
        for f, otra in enumerate(puestas)
    )


def reinas(n, puestas=()):
    """Cada forma de poner n reinas sin ataques: la columna de cada fila."""
    if len(puestas) == n:
        yield puestas
        return
    for columna in range(n):
        if not atacada(puestas, columna):
            yield from reinas(n, puestas + (columna,))
