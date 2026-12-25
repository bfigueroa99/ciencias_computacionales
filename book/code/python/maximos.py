"""El máximo de cada ventana de k seguidos, con un deque: O(n) y no O(n k)."""

from collections import deque


def maximos_por_ventana(valores, k):
    """El mayor de valores[i:i + k] para cada i, en orden.

    El deque guarda posiciones, no valores: así se sabe cuándo una ya salió de la
    ventana. Sus valores van de mayor a menor, y el del frente es el máximo.
    """
    if k < 1:
        raise ValueError("la ventana tiene que tener al menos 1 elemento")
    candidatas = deque()
    maximos = []
    for i, valor in enumerate(valores):
        while candidatas and valores[candidatas[-1]] <= valor:
            candidatas.pop()  # uno más nuevo y no menor: este ya nunca será el máximo
        candidatas.append(i)
        if candidatas[0] == i - k:
            candidatas.popleft()  # el del frente quedó fuera de la ventana
        if i >= k - 1:
            maximos.append(valores[candidatas[0]])
    return maximos
