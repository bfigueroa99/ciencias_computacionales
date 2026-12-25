import random

import pytest

from maximos import maximos_por_ventana


def a_mano(valores, k):
    return [max(valores[i:i + k]) for i in range(len(valores) - k + 1)]


def test_el_ejemplo_del_libro():
    assert maximos_por_ventana([9, 4, 6, 2, 1, 8], 3) == [9, 6, 6, 8]


@pytest.mark.parametrize("valores, k, esperado", [
    ([], 1, []),                     # sin valores no hay ventanas
    ([4], 1, [4]),                   # un elemento
    ([2, 9, 4], 1, [2, 9, 4]),       # ventana de uno: cada valor
    ([2, 9, 4], 3, [9]),             # una sola ventana: toda la lista
    ([2, 9, 4], 4, []),              # la ventana no cabe
    ([5, 5, 5, 5], 2, [5, 5, 5]),    # repetidos
    ([1, 2, 3, 4, 5], 2, [2, 3, 4, 5]),  # subiendo: cada nuevo bota al anterior
    ([5, 4, 3, 2, 1], 2, [5, 4, 3, 2]),  # bajando: el máximo sale por la edad
    ([3, 1, 3, 1, 3], 2, [3, 3, 3, 3]),  # un repetido sale y el otro queda
])
def test_bordes(valores, k, esperado):
    assert maximos_por_ventana(valores, k) == esperado


@pytest.mark.parametrize("k", [0, -1])
def test_una_ventana_sin_largo_es_un_error(k):
    with pytest.raises(ValueError, match="al menos 1"):
        maximos_por_ventana([1, 2], k)


def test_contra_mirar_cada_ventana():
    azar = random.Random(104)
    for _ in range(2_000):
        valores = [azar.randint(-5, 5) for _ in range(azar.randint(0, 25))]
        k = azar.randint(1, 8)
        assert maximos_por_ventana(valores, k) == a_mano(valores, k), (valores, k)


def contar(monkeypatch, valores, k):
    """Cuántas entran, cuántas salen por atrás y por delante, y el largo mayor del deque."""
    import maximos

    cuenta = {"entra": 0, "atras": 0, "delante": 0, "largo": 0}

    class Contada(maximos.deque):
        def append(self, x):
            super().append(x)
            cuenta["entra"] += 1
            cuenta["largo"] = max(cuenta["largo"], len(self))

        def pop(self):
            cuenta["atras"] += 1
            return super().pop()

        def popleft(self):
            cuenta["delante"] += 1
            return super().popleft()

    monkeypatch.setattr(maximos, "deque", Contada)
    assert maximos.maximos_por_ventana(valores, k) == a_mano(valores, k)
    return cuenta


def test_bajando_cada_una_sale_por_delante(monkeypatch):
    """El costo: O(n), no O(n k). Bajando, nadie pierde y todas salen por la edad."""
    n, k = 10_000, 500
    cuenta = contar(monkeypatch, list(range(n, 0, -1)), k)
    assert cuenta == {"entra": n, "atras": 0, "delante": n - k, "largo": k + 1}


def test_subiendo_cada_una_sale_por_atras(monkeypatch):
    """Subiendo, cada nueva bota a la anterior: el deque nunca guarda más de una."""
    n, k = 10_000, 500
    cuenta = contar(monkeypatch, list(range(n)), k)
    assert cuenta == {"entra": n, "atras": n - 1, "delante": 0, "largo": 1}


def test_un_repetido_bota_al_anterior(monkeypatch):
    """Ante un empate queda solo el más nuevo, que sale después: el deque no crece."""
    import maximos

    largos = []

    class Medida(maximos.deque):
        def append(self, x):
            super().append(x)
            largos.append(len(self))

    monkeypatch.setattr(maximos, "deque", Medida)
    assert maximos.maximos_por_ventana([5] * 100, 10) == [5] * 91
    assert max(largos) == 1
