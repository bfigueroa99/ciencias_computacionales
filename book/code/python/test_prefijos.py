import random
from itertools import islice

import pytest

from prefijos import Prefijos

DEL_LIBRO = ["sol", "sal", "sala", "mes"]


def cuantos_nodos(nodo):
    return 1 + sum(cuantos_nodos(hijo) for hijo in nodo.hijos.values())


def test_una_palabra_esta_solo_si_se_agrego():
    prefijos = Prefijos(DEL_LIBRO)
    assert all(palabra in prefijos for palabra in DEL_LIBRO)
    assert [p for p in ("", "s", "sa", "salas", "so", "sola", "x", "Sol") if p in prefijos] == []


def test_completar_da_las_que_empiezan_asi_en_orden():
    prefijos = Prefijos(DEL_LIBRO)
    assert list(prefijos.completar("sa")) == ["sal", "sala"]
    assert list(prefijos.completar("s")) == ["sal", "sala", "sol"]
    assert list(prefijos.completar("")) == ["mes", "sal", "sala", "sol"]
    assert list(prefijos.completar("sala")) == ["sala"]
    assert list(prefijos.completar("salsa")) == []


@pytest.mark.parametrize("palabras", [[], [""], ["a"], ["a", "a"], ["", "a", "aa"], ["b", "ab", "a"]])
def test_bordes(palabras):
    prefijos = Prefijos(palabras)
    assert list(prefijos.completar("")) == sorted(set(palabras))
    assert ("" in prefijos) == ("" in palabras)


def test_contra_mirarlas_todas():
    azar = random.Random(96)
    for _ in range(200):
        palabras = ["".join(azar.choices("abc", k=azar.randint(0, 5))) for _ in range(azar.randint(0, 20))]
        prefijos = Prefijos(palabras)
        for _ in range(10):
            texto = "".join(azar.choices("abc", k=azar.randint(0, 4)))
            assert (texto in prefijos) == (texto in palabras)
            assert list(prefijos.completar(texto)) == sorted({p for p in palabras if p.startswith(texto)})


def test_las_que_empiezan_igual_comparten_el_camino():
    assert cuantos_nodos(Prefijos(DEL_LIBRO).raiz) == 1 + len({"s", "sa", "sal", "sala", "so", "sol", "m", "me", "mes"})


def test_pedir_pocas_no_recorre_todo():
    # Con completar entregando de a una, las tres primeras no miran las otras miles.
    prefijos = Prefijos(f"{n:05}" for n in range(20_000))
    pedidos = 0

    class Contados(dict):
        def __getitem__(self, letra):
            nonlocal pedidos
            pedidos += 1
            return super().__getitem__(letra)

    def contar(nodo):
        for hijo in nodo.hijos.values():
            contar(hijo)
        nodo.hijos = Contados(nodo.hijos)

    contar(prefijos.raiz)
    assert list(islice(prefijos.completar("01"), 3)) == ["01000", "01001", "01002"]
    assert pedidos < 50


def test_una_palabra_muy_larga_no_topa_con_el_limite_de_llamadas():
    larga = "a" * 5_000
    assert list(Prefijos([larga]).completar("a")) == [larga]
