def ordenar_burbuja(datos, clave=lambda x: x):
    """Ordena con burbuja (bubble sort). Devuelve una lista nueva.

    Tiempo: O(n^2) en el peor caso y en el promedio; O(n) si ya está ordenada.
    Espacio extra: O(n) por la copia (O(1) si se ordenara en el lugar). Estable.
    """
    lista = list(datos)  # copia: no se modifica la entrada
    n = len(lista)
    for pasada in range(n - 1):
        hubo_intercambio = False
        # Tras cada pasada, el mayor de lo que queda ya está al final.
        for i in range(n - 1 - pasada):
            if clave(lista[i]) > clave(lista[i + 1]):  # '>' estricto: estable
                lista[i], lista[i + 1] = lista[i + 1], lista[i]
                hubo_intercambio = True
        if not hubo_intercambio:  # nada que cambiar: ya está ordenada
            break
    return lista
