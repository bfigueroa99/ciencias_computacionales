"""Elegir charlas para una sola sala: un algoritmo voraz."""

# nombre, hora en que parte y hora en que termina
CHARLAS = [
    ("Arte", 9, 15),
    ("Bases", 10, 12),
    ("Clima", 12, 15),
    ("Datos", 14, 16),
    ("Escuela", 15, 18),
]


def elegir(charlas):
    """La mayor cantidad de charlas que caben sin cruzarse: O(n log n).

    Cada una termina después de partir. Una puede partir justo cuando termina otra.
    """
    elegidas = []
    libre = None  # hora en que se desocupa la sala
    for nombre, parte, termina in sorted(charlas, key=lambda charla: charla[2]):
        if libre is None or parte >= libre:
            elegidas.append(nombre)
            libre = termina
    return elegidas
