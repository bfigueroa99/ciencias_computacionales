from operator import add, mul, sub, truediv

PRIORIDAD = {"(": 0, "+": 1, "-": 1, "*": 2, "/": 2}
CUENTA = {"+": add, "-": sub, "*": mul, "/": truediv}
CIFRAS = "0123456789"


def separar(texto):
    """Las partes: "(12+3)*4" da ["(", "12", "+", "3", ")", "*", "4"]."""
    partes = []
    anterior = " "
    for letra in texto:
        if letra in CIFRAS and anterior in CIFRAS:
            partes[-1] += letra
        elif letra != " ":
            partes.append(letra)
        anterior = letra
    return partes


def calcular(texto):
    """El valor de una cuenta con + - * / y paréntesis, en una pasada: O(n)."""
    numeros, pendientes = [], []

    def resolver():
        b, a = numeros.pop(), numeros.pop()  # el de arriba es el segundo
        numeros.append(CUENTA[pendientes.pop()](a, b))

    toca_numero = True  # o un paréntesis que se abre
    for parte in separar(texto):
        if toca_numero and parte == "(":
            pendientes.append(parte)
        elif toca_numero and parte[0] in CIFRAS:
            numeros.append(int(parte))
            toca_numero = False
        elif not toca_numero and parte in CUENTA:
            while pendientes and PRIORIDAD[pendientes[-1]] >= PRIORIDAD[parte]:
                resolver()
            pendientes.append(parte)
            toca_numero = True
        elif not toca_numero and parte == ")":
            while pendientes and pendientes[-1] != "(":
                resolver()
            if not pendientes:
                raise ValueError("sobra un )")
            pendientes.pop()
        else:
            raise ValueError(f"{parte!r} no va ahí")
    if toca_numero:
        raise ValueError("falta un número al final")
    while pendientes:
        if pendientes[-1] == "(":
            raise ValueError("falta un )")
        resolver()
    return numeros.pop()
