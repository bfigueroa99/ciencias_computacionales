"""Pruebas de book/code/python/arbol.py contra un set y sorted."""
import random
import re
from pathlib import Path

import pytest
from arbol import ArbolBusqueda

CAPITULO = Path(__file__).parents[2] / "chapters" / "algoritmos.tex"
DEL_LIBRO = [8, 3, 10, 1, 6, 14, 4]


def _bien_formado(nodo, desde=float("-inf"), hasta=float("inf")):
    if nodo is None:
        return True
    return (desde < nodo.dato < hasta and _bien_formado(nodo.izquierda, desde, nodo.dato)
            and _bien_formado(nodo.derecha, nodo.dato, hasta))


def _forma(nodo):
    return nodo and [nodo.dato, _forma(nodo.izquierda), _forma(nodo.derecha)]


def test_el_arbol_del_libro():
    a = ArbolBusqueda(DEL_LIBRO)
    assert _forma(a.raiz) == [8, [3, [1, None, None], [6, [4, None, None], None]], [10, None, [14, None, None]]]
    assert list(a) == [1, 3, 4, 6, 8, 10, 14]
    assert a.altura() == 3
    assert 6 in a and 7 not in a


def test_la_figura_es_el_arbol_del_ejemplo():
    texto = CAPITULO.read_text(encoding="utf-8")
    figura = next(f for f in re.findall(r"\\begin\{figure\}.*?\\end\{figure\}", texto, re.S) if "fig:arbol" in f)
    dibujados = re.findall(r"\((n\d+)\) at \(([-\d.]+), ([-\d.]+)\) \{(\d+)\}", figura)
    rotulo = {nombre: int(dato) for nombre, _, _, dato in dibujados}
    lugar = {int(dato): (float(x), float(y)) for _, x, y, dato in dibujados}
    arbol = ArbolBusqueda(DEL_LIBRO)

    def aristas(nodo):
        for hijo in filter(None, (nodo.izquierda, nodo.derecha)):
            yield nodo.dato, hijo.dato
            yield from aristas(hijo)

    assert figura.count(r"\node") == len(lugar) == len(DEL_LIBRO)
    lineas = re.findall(r"(n\d+)/(n\d+)", figura)
    assert {(rotulo[a], rotulo[b]) for a, b in lineas} == set(aristas(arbol.raiz))
    # De izquierda a derecha se leen en orden, y todos los pisos tienen el mismo alto.
    assert sorted(lugar, key=lugar.get) == list(arbol)
    assert {round(lugar[a][1] - lugar[b][1], 6) for a, b in aristas(arbol.raiz)} == {1.2}
    leyenda = " ".join(figura[figura.index("]{Al insertar"):].split())
    orden, altura = re.search(r"insertar (.*?), en ese orden, .*? altura (\d+)", leyenda).groups()
    assert [int(n) for n in re.findall(r"\d+", orden)] == DEL_LIBRO
    assert int(altura) == arbol.altura()


def test_borrar_los_tres_casos_del_libro():
    a = ArbolBusqueda(DEL_LIBRO)
    a.borrar(1)  # una hoja
    a.borrar(10)  # un hijo: el 14 sube
    assert a.raiz.derecha.dato == 14
    a.borrar(8)  # dos hijos: sube el menor de los mayores
    assert a.raiz.dato == 14 and list(a) == [3, 4, 6, 14]
    b = ArbolBusqueda(DEL_LIBRO)
    b.borrar(3)
    assert b.raiz.izquierda.dato == 4 and list(b) == [1, 4, 6, 8, 10, 14]


def test_vacio_uno_y_repetidos():
    a = ArbolBusqueda()
    assert (list(a), a.altura(), 1 in a) == ([], -1, False)
    a.borrar(1)
    a.insertar(1)
    a.insertar(1)
    assert (list(a), a.altura()) == ([1], 0)
    a.borrar(1)
    assert a.raiz is None


def test_contra_un_set():
    rng = random.Random(54)
    for _ in range(150):
        a, ref = ArbolBusqueda(), set()
        for _ in range(rng.randint(0, 40)):
            x = rng.randint(0, 15)
            if rng.random() < 0.6:
                a.insertar(x)
                ref.add(x)
            else:
                a.borrar(x)
                ref.discard(x)
            assert _bien_formado(a.raiz)
        assert list(a) == sorted(ref)
        assert all((x in a) == (x in ref) for x in range(-1, 17))


class _QueCuenta(int):
    miradas = 0

    def __eq__(self, otro):
        _QueCuenta.miradas += 1
        return int(self) == int(otro)

    def __ne__(self, otro):
        return not self == otro


def test_buscar_baja_por_un_solo_camino():
    datos = random.Random(5).sample(range(1000), 1000)
    a = ArbolBusqueda(datos)
    for x in datos[::50]:
        _QueCuenta.miradas = 0
        assert _QueCuenta(x) in a
        assert _QueCuenta.miradas <= a.altura() + 1


def test_ordenados_dan_una_lista_y_al_azar_no():
    assert ArbolBusqueda(range(500)).altura() == 499
    al_azar = list(range(500))
    random.Random(54).shuffle(al_azar)
    assert ArbolBusqueda(al_azar).altura() < 30


def test_mil_al_azar_dan_unos_21_de_altura():
    rng = random.Random(55)
    alturas = [ArbolBusqueda(rng.sample(range(1000), 1000)).altura() for _ in range(60)]
    assert min(alturas) >= 9  # en 9 pisos bajo la raíz caben 2**10 - 1 = 1023
    assert 20 < sum(alturas) / len(alturas) < 22


def test_insertar_ordenados_topa_con_el_limite_de_llamadas():
    with pytest.raises(RecursionError):
        ArbolBusqueda(range(2000))
