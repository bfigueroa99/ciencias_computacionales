"""Dos índices que no vuelven atrás: O(n) donde probar todos los pares cuesta O(n^2)."""


def par_que_suma(datos, meta):
    """Los índices de dos elementos de una lista ordenada que suman meta, o None."""
    izq, der = 0, len(datos) - 1
    while izq < der:  # si hay un par, está entre izq y der
        suma = datos[izq] + datos[der]
        if suma == meta:
            return izq, der
        if suma < meta:
            izq += 1  # ni con el mayor que queda alcanza: datos[izq] no sirve
        else:
            der -= 1  # ni con el menor que queda baja: datos[der] no sirve
    return None


def tramo_mas_corto(valores, meta):
    """Los (inicio, fin) del tramo seguido más corto que suma meta o más, o None.

    El tramo es valores[inicio:fin]. Exige valores >= 0 y meta > 0.
    """
    mejor = None
    inicio = suma = 0
    for fin, valor in enumerate(valores, start=1):
        suma += valor  # entra uno por la derecha
        while suma >= meta:  # mientras alcance, sale uno por la izquierda
            if mejor is None or fin - inicio < mejor[1] - mejor[0]:
                mejor = inicio, fin
            suma -= valores[inicio]
            inicio += 1
    return mejor
