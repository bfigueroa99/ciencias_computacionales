def tabla_de_edicion(a, b):
    """tabla[i][j]: el mínimo de cambios para llevar a[:i] a b[:j].

    Tiempo y espacio: O(len(a) * len(b)).
    """
    tabla = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        for j in range(len(b) + 1):
            if i == 0 or j == 0:  # de nada a algo, o al revés: letra por letra
                tabla[i][j] = i + j
            elif a[i - 1] == b[j - 1]:
                tabla[i][j] = tabla[i - 1][j - 1]
            else:
                reemplazar = tabla[i - 1][j - 1]
                borrar = tabla[i - 1][j]
                agregar = tabla[i][j - 1]
                tabla[i][j] = 1 + min(reemplazar, borrar, agregar)
    return tabla


def alinear(a, b):
    """Las letras de a frente a las de b, con "" donde se agrega o se borra una."""
    tabla = tabla_de_edicion(a, b)
    pares = []
    i, j = len(a), len(b)
    while i > 0 or j > 0:
        iguales = i > 0 and j > 0 and a[i - 1] == b[j - 1]
        if iguales or (i > 0 and j > 0 and tabla[i][j] == 1 + tabla[i - 1][j - 1]):  # en diagonal
            i, j = i - 1, j - 1
            pares.append((a[i], b[j]))
        elif i > 0 and tabla[i][j] == 1 + tabla[i - 1][j]:  # borrar
            i -= 1
            pares.append((a[i], ""))
        else:  # agregar
            j -= 1
            pares.append(("", b[j]))
    return pares[::-1]
