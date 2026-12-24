CIFRAS = "0123456789abcdef"


def en_base(n, base=2):
    """Escribe un entero desde 0 en otra base, de 2 a 16."""
    if n < 0 or not 2 <= base <= 16:
        raise ValueError("solo desde 0, y en base 2 a 16")
    if n == 0:
        return "0"
    cifras = []
    while n > 0:
        cifras.append(CIFRAS[n % base])  # la última cifra es el resto
        n //= base
    return "".join(reversed(cifras))


def desde_base(texto, base=2):
    """Lo contrario: el número que está escrito en esa base."""
    if not texto:
        raise ValueError("no hay cifras")
    n = 0
    for cifra in texto:
        n = n * base + CIFRAS[:base].index(cifra)
    return n


def cuantos_unos(n):
    """Cuántos unos tiene n en binario, con una vuelta por cada uno."""
    if n < 0:
        raise ValueError("solo desde 0")
    vueltas = 0
    while n:
        n &= n - 1  # apaga el uno de más a la derecha
        vueltas += 1
    return vueltas


def complemento_a_dos(n, bits=8):
    """Cómo se guarda un entero, también negativo, en una cantidad fija de bits."""
    if not -(2 ** (bits - 1)) <= n < 2 ** (bits - 1):
        raise OverflowError(f"{n} no cabe en {bits} bits")
    return en_base(n % 2**bits).zfill(bits)
