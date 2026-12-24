def mediana(numeros):
    """El número del medio, una vez ordenados.

    Si la cantidad es par, el promedio de los dos del medio.
    """
    if not numeros:
        raise ValueError("no hay números")
    orden = sorted(numeros)
    medio = len(orden) // 2
    if len(orden) % 2 == 1:
        return orden[medio]
    return (orden[medio - 1] + orden[medio]) / 2
