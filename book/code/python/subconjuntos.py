"""Todos los subconjuntos de una lista: 2^n de ellos, O(n * 2^n) en total.

Cada subconjunto corresponde a un número de n bits: el bit i dice si
el elemento i entra. Contar de 0 a 2^n - 1 los recorre todos.
"""


def _elegidos(datos, mascara):
    """Los elementos cuyo bit está en 1 en la máscara."""
    return [datos[i] for i in range(len(datos)) if mascara >> i & 1]


def subconjuntos(datos):
    """Devuelve los 2^n subconjuntos, cada uno en el orden de datos.

    Cuenta posiciones, no valores: [1, 1] da [], [1], [1] y [1, 1].
    """
    return [_elegidos(datos, mascara) for mascara in range(2 ** len(datos))]


def suma_exacta(datos, objetivo):
    """Busca un subconjunto que sume objetivo probándolos todos.

    Devuelve (subconjunto, revisados), o (None, 2^n) si no hay.
    Cada prueba suma hasta n números: O(n * 2^n) en el peor caso.
    """
    for mascara in range(2 ** len(datos)):
        candidato = _elegidos(datos, mascara)
        if sum(candidato) == objetivo:
            return candidato, mascara + 1
    return None, 2 ** len(datos)
