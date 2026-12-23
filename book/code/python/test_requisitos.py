import graphlib
import itertools
import random

import pytest
from requisitos import MALLA, orden_topologico, semestres


def _vale(orden, requisitos):
    lugar = {curso: i for i, curso in enumerate(orden)}
    return sorted(orden) == sorted(requisitos) and all(
        lugar[previo] < lugar[curso] for curso in requisitos for previo in requisitos[curso])


def test_el_ejemplo_del_libro():
    orden = orden_topologico(MALLA)
    assert orden == ["Programación", "Cálculo", "Estructuras", "Algoritmos", "Datos", "Tesis"]
    assert not _vale(list(MALLA), MALLA)  # el orden en que están escritos no sirve
    assert semestres(MALLA) == {
        "Programación": 1, "Cálculo": 1, "Estructuras": 2, "Datos": 3, "Algoritmos": 3, "Tesis": 4}


@pytest.mark.parametrize("requisitos", [{}, {"a": []}, {"a": [], "b": []}, {"b": ["a"], "a": []}])
def test_bordes(requisitos):
    assert _vale(orden_topologico(requisitos), requisitos)


def test_un_requisito_que_no_es_curso_es_un_error():
    with pytest.raises(KeyError):
        orden_topologico({"b": ["a"]})


def test_graphlib_reclama_el_ciclo_al_recorrer_y_no_al_pedir_el_orden():
    orden = graphlib.TopologicalSorter({"a": ["b"], "b": ["a"]}).static_order()
    with pytest.raises(graphlib.CycleError):
        next(orden)


@pytest.mark.parametrize("requisitos", [{"a": ["a"]}, {"a": ["b"], "b": ["a"]}, {**MALLA, "Programación": ["Tesis"]}])
def test_con_un_ciclo_no_hay_orden(requisitos):
    with pytest.raises(ValueError, match="ciclo"):
        orden_topologico(requisitos)


def test_contra_probar_todos_los_ordenes_y_contra_graphlib():
    azar = random.Random(68)
    con_ciclo = 0
    for _ in range(300):
        cursos = "abcde"[:azar.randint(1, 5)]
        requisitos = {c: [p for p in cursos if p != c and azar.random() < 0.25] for c in cursos}
        if any(_vale(orden, requisitos) for orden in itertools.permutations(cursos)):
            assert _vale(orden_topologico(requisitos), requisitos)
            assert _vale(list(graphlib.TopologicalSorter(requisitos).static_order()), requisitos)
        else:
            con_ciclo += 1
            with pytest.raises(ValueError):
                orden_topologico(requisitos)
            with pytest.raises(graphlib.CycleError):
                list(graphlib.TopologicalSorter(requisitos).static_order())
    assert 50 < con_ciclo < 250  # el azar dio de los dos


def test_un_semestre_es_el_largo_de_la_cadena_mas_larga():
    azar = random.Random(69)
    for _ in range(100):
        requisitos = {n: [m for m in range(n) if azar.random() < 0.3] for n in range(7)}

        def cadena(n):
            return 1 + max(map(cadena, requisitos[n]), default=0)

        assert semestres(requisitos) == {n: cadena(n) for n in requisitos}


def test_recorre_la_lista_de_requisitos_una_vez():
    vistos = []

    class Previos(list):
        def __iter__(self):
            for x in super().__iter__():
                vistos.append(x)
                yield x

    n = 60
    requisitos = {i: Previos(range(i)) for i in range(n)}
    assert orden_topologico(requisitos) == list(range(n))
    assert len(vistos) == n * (n - 1) // 2  # E: cada arista una vez
