import tracemalloc
from itertools import count, islice

import pytest

from generadores import contar, hojas, lotes, notas, promedio


def test_llamar_a_un_generador_no_corre_su_cuerpo():
    leidas = []

    def lineas():
        for linea in ["6.0\n", "4.0\n"]:
            leidas.append(linea)
            yield linea

    recorrido = notas(lineas())
    assert leidas == []
    assert next(recorrido) == 6.0
    assert leidas == ["6.0\n"]  # leyó una línea, no las dos


def test_next_avanza_hasta_el_yield_siguiente_y_al_final_lanza_stopiteration():
    recorrido = notas(["6.0\n", "\n", "4.0\n"])
    assert [next(recorrido), next(recorrido)] == [6.0, 4.0]
    with pytest.raises(StopIteration):
        next(recorrido)


def test_un_generador_se_recorre_una_sola_vez():
    recorrido = notas(["6.0", "4.0"])
    assert list(recorrido) == [6.0, 4.0]
    assert list(recorrido) == []


def test_contar_no_termina_y_se_corta_desde_afuera():
    assert list(islice(contar(5), 3)) == [5, 6, 7]
    assert next(contar()) == 0


def test_la_memoria_no_crece_con_la_cantidad():
    def maximo(cantidad, reunir):
        tracemalloc.start()
        promedio(reunir(n % 7 for n in range(cantidad)))
        usado = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        return usado

    assert maximo(100_000, iter) < 2 * maximo(1_000, iter)
    assert maximo(100_000, list) > 50 * maximo(1_000, list)


def test_promedio():
    assert promedio(notas(["6.0", "", "4.0"])) == 5.0
    with pytest.raises(ValueError):
        promedio([])


def test_lotes():
    assert list(islice(lotes(range(7), 3), 4)) == [[0, 1, 2], [3, 4, 5], [6]]
    assert list(lotes([], 3)) == []
    assert list(lotes([1, 2], 1)) == [[1], [2]]
    assert next(lotes(count(), 2)) == [0, 1]  # también de un recorrido sin fin


def test_iter_de_una_lista_es_nuevo_y_el_de_un_generador_es_el_mismo():
    valores, recorrido = [1, 2], contar()
    assert next(iter(valores)) == next(iter(valores)) == 1
    assert iter(recorrido) is recorrido
    with pytest.raises(TypeError):
        next(valores)


def test_leer_fuera_del_with_falla(tmp_path):
    ruta = tmp_path / "notas.txt"
    ruta.write_text("6.0\n4.0\n", encoding="utf-8")
    with open(ruta, encoding="utf-8") as archivo:
        assert promedio(notas(archivo)) == 5.0
        pendientes = notas(archivo)
    with pytest.raises(ValueError, match="closed file"):
        next(pendientes)


def test_un_generador_no_tiene_largo_ni_posiciones():
    recorrido = contar()
    with pytest.raises(TypeError):
        len(recorrido)
    with pytest.raises(TypeError):
        recorrido[0]


def test_lotes_reclama_al_pedir_el_primero_y_no_al_llamar():
    recorrido = lotes([1], 0)
    with pytest.raises(ValueError):
        next(recorrido)


def test_hojas():
    assert list(hojas([1, [2, [3, []], 4], 5])) == [1, 2, 3, 4, 5]


def test_yield_solo_entrega_el_generador_de_la_otra_sin_recorrerlo():
    def hojas_mal(arbol):
        for rama in arbol:
            yield hojas_mal(rama) if isinstance(rama, list) else rama

    primero, segundo = hojas_mal([1, [2]])
    assert primero == 1
    assert list(segundo) == [2]


def test_las_expresiones_del_libro():
    valores = [3, -1, 4]
    cuadrados = (x * x for x in valores)
    assert next(cuadrados) == 9
    assert sum(x * x for x in valores) == 26
    pedidos = []
    assert any(pedidos.append(x) or x < 0 for x in valores)
    assert pedidos == [3, -1]  # any deja de pedir en el primero que cumple
    assert 4 in (recorrido := iter(valores))
    assert list(recorrido) == []  # buscar también gasta
