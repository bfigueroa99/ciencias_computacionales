def menos_monedas(monedas, monto):
    """La menor cantidad de monedas que suma monto, o None si no se puede.

    Tiempo: O(monto * len(monedas)). Espacio: O(monto).
    """
    ultima = {0: None}  # para cada monto que se puede pagar, su última moneda
    cuantas = {0: 0}
    for m in range(1, monto + 1):
        for moneda in monedas:
            resto = m - moneda
            if resto in cuantas and cuantas[resto] + 1 < cuantas.get(m, m + 1):
                cuantas[m] = cuantas[resto] + 1
                ultima[m] = moneda
    if monto not in cuantas:
        return None
    pago = []
    while monto > 0:  # se deshace el camino, moneda por moneda
        pago.append(ultima[monto])
        monto -= ultima[monto]
    return pago


def hay_suma(datos, objetivo):
    """¿Hay un subconjunto que sume objetivo? datos: enteros no negativos."""
    sumas = {0}  # lo que se puede sumar con los elementos vistos
    for x in datos:
        sumas |= {s + x for s in sumas if s + x <= objetivo}
    return objetivo in sumas
