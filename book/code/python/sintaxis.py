def clasificar(n):
    """if / elif / else: se prueba en orden y corre solo el primer bloque que calza."""
    if n < 0:
        return "negativo"
    elif n == 0:
        return "cero"
    else:
        return "positivo"


def contar_vocales(texto):
    """for recorre cualquier secuencia: aquí, los caracteres de un texto."""
    cuenta = 0
    for letra in texto.lower():
        if letra in "aeiouáéíóú":
            cuenta += 1
    return cuenta


def suma_de_digitos(n):
    """while repite mientras la condición sea verdadera."""
    if n < 0:
        raise ValueError("solo números naturales")
    suma = 0
    while n > 0:
        suma += n % 10  # el último dígito
        n //= 10  # se lo quita
    return suma


if __name__ == "__main__":  # solo al correrlo como programa, no al importarlo
    print(0, "es", clasificar(0))
    print(repr("murciélago"), "tiene", contar_vocales("murciélago"), "vocales")
    print(1234, "suma", suma_de_digitos(1234))
