"""Pruebas de book/code/python/monticulo.py contra sorted y heapq."""
import heapq
import random

import pytest
from monticulo import Monticulo, los_k_mayores, ordenar_monticulo

DEL_LIBRO = [5, 8, 3, 9, 1, 7]


def _cumple(m):
    d = m._datos
    return all(d[(i - 1) // 2] <= d[i] for i in range(1, len(d)))


def test_el_ejemplo_del_libro():
    m = Monticulo(DEL_LIBRO)
    assert m._datos == [1, 5, 3, 9, 8, 7]
    m.poner(2)
    assert m._datos == [1, 5, 2, 9, 8, 7, 3]
    m = Monticulo(DEL_LIBRO)
    assert m.sacar() == 1
    assert m._datos == [3, 5, 7, 9, 8]


def test_vacio_y_uno():
    m = Monticulo()
    with pytest.raises(IndexError, match="montículo vacío"):
        m.sacar()
    with pytest.raises(IndexError, match="montículo vacío"):
        m.menor()
    m.poner(4)
    assert (m.menor(), len(m), m.sacar(), len(m)) == (4, 1, 4, 0)


def test_contra_heapq_con_operaciones_al_azar():
    rng = random.Random(58)
    for _ in range(150):
        datos = [rng.randint(0, 9) for _ in range(rng.randint(0, 12))]
        m, ref = Monticulo(datos), datos[:]
        heapq.heapify(ref)
        for _ in range(30):
            if ref and rng.random() < 0.5:
                assert m.sacar() == heapq.heappop(ref)
            else:
                x = rng.randint(0, 9)
                m.poner(x)
                heapq.heappush(ref, x)
            assert _cumple(m) and len(m) == len(ref)


def test_no_toca_la_entrada():
    datos = [3, 1, 2]
    assert ordenar_monticulo(datos) == [1, 2, 3] and datos == [3, 1, 2]


def test_ordenar_y_los_k_mayores_contra_sorted():
    rng = random.Random(59)
    for _ in range(200):
        datos = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
        assert ordenar_monticulo(datos) == sorted(datos)
        k = rng.randint(0, 8)
        assert los_k_mayores(datos, k) == sorted(datos)[max(0, len(datos) - k):]


class _QueCuenta(int):
    miradas = 0

    def __lt__(self, otro):
        _QueCuenta.miradas += 1
        return int(self) < int(otro)

    def __le__(self, otro):
        _QueCuenta.miradas += 1
        return int(self) <= int(otro)


def _comparaciones(funcion):
    _QueCuenta.miradas = 0
    funcion()
    return _QueCuenta.miradas


def test_los_cambios_al_armarlo_no_pasan_de_n(monkeypatch):
    cambios = []
    cambiar = Monticulo._cambiar
    monkeypatch.setattr(Monticulo, "_cambiar", lambda *a: (cambios.append(1), cambiar(*a)))
    for n in range(1, 200):
        cambios.clear()
        Monticulo(range(n, 0, -1))
        assert len(cambios) <= n


def test_armarlo_es_lineal_y_sacar_logaritmico():
    n = 4095
    datos = [_QueCuenta(x) for x in range(n, 0, -1)]
    assert _comparaciones(lambda: Monticulo(datos)) <= 2 * n
    m = Monticulo(datos)
    assert _comparaciones(m.sacar) <= 2 * 12
    assert _comparaciones(lambda: m.poner(_QueCuenta(0))) <= 12


def test_ordenar_es_n_log_n_y_los_k_mayores_n_log_k(monkeypatch):
    n, k = 1023, 7  # alturas 9 y, con k + 1 guardados, 3
    datos = [_QueCuenta(x) for x in range(n)]  # cada uno desplaza al menor: el peor caso para los k mayores
    assert _comparaciones(lambda: ordenar_monticulo(datos)) <= 2 * n + 2 * 9 * n
    assert _comparaciones(lambda: los_k_mayores(datos, k)) <= (3 + 2 * 3) * n + 2 * 3 * k
    largos = []
    poner = Monticulo.poner
    monkeypatch.setattr(Monticulo, "poner", lambda m, x: (poner(m, x), largos.append(len(m))))
    los_k_mayores(range(100), k)
    assert max(largos) == k + 1


def test_un_igual_no_se_cambia_de_lugar(monkeypatch):
    m = Monticulo([2, 2])
    monkeypatch.setattr(Monticulo, "_cambiar", lambda *a: pytest.fail("cambió dos iguales"))
    m.poner(2)
    m.sacar()
