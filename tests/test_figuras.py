"""Las figuras del libro contra el código que ilustran.

Se dibujan a mano con TikZ, así que nada impide que mientan. `leer_figura` saca del .tex lo que ve el
lector (rótulos, lugares, líneas y leyenda) y rechaza lo que no sabe leer: una figura nueva o un dibujo
de más no pasan sin que alguien los mire. Cada figura se declara con `@ilustra`.
"""
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

import pytest

LIBRO = Path(__file__).parents[1] / "book"
CAPITULOS = sorted((LIBRO / "chapters").glob("*.tex"))


class Linea(NamedTuple):
    de: str
    a: str
    rotulo: str  # vacío si no lleva
    estilo: str


class Figura(NamedTuple):
    nodos: dict  # rótulo -> (x, y)
    notas: dict  # (x, y) -> texto suelto
    lineas: list  # Linea, por los rótulos de sus nodos
    leyenda: str


_NUMERO = r"-?\d+(?:\.\d+)?"
_LUGAR = rf"\((?P<x>{_NUMERO}|\\x), (?P<y>{_NUMERO})\)"
_NODO = re.compile(rf"\\node(?:\[(?P<estilo>[^\]]*)\])?(?: \((?P<nombre>\w+)\))? at {_LUGAR} \{{(?P<rotulo>[^{{}}]*)\}};")
_TRAZO = re.compile(r"\\draw\[([^\]]*)\] \((\w+)\) -- (?:node\[largo\] \{([^{}]*)\} )?\((\w+)\);")
_CICLO = re.compile(r"\\foreach (?P<variables>[\\\w/]+) in \{(?P<valores>[^{}]*)\}\s*(?P<cuerpo>\\(?:node|draw)[^;]*;)")


def _figuras():
    """{etiqueta: texto del entorno figure}, sin comentarios."""
    figuras = {}
    for ruta in CAPITULOS:
        texto = re.sub(r"(?<!\\)%.*", "", ruta.read_text(encoding="utf-8"))
        for f in re.findall(r"\\begin\{figure\}.*?\\end\{figure\}", texto, re.S):
            figuras[re.search(r"\\label\{([^}]+)\}", f).group(1)] = f
    return figuras


def _desplegar(dibujo):
    """Cada \\foreach, escrito de corrido: una orden por vuelta."""
    def vueltas(m):
        variables = m["variables"].split("/")
        ordenes = []
        for valores in m["valores"].split(","):
            orden = m["cuerpo"]
            for variable, valor in zip(variables, valores.strip().split("/"), strict=True):
                orden = re.sub(re.escape(variable) + r"(?![a-zA-Z])", valor, orden)
            ordenes.append(orden)
        return "\n".join(ordenes)
    return _CICLO.sub(vueltas, dibujo)


def interpretar(texto):
    dibujo = _desplegar(re.search(r"\\begin\{tikzpicture\}(.*?)\\end\{tikzpicture\}", texto, re.S).group(1))
    nodos, notas, nombres = {}, {}, {}
    for m in _NODO.finditer(dibujo):
        lugar = float(m["x"]), float(m["y"])
        if m["nombre"]:
            assert m["rotulo"] not in nodos and lugar not in nodos.values(), f"nodo repetido: {m['rotulo']}"
            nodos[m["rotulo"]] = lugar
            nombres[m["nombre"]] = m["rotulo"]
        else:
            notas[lugar] = m["rotulo"]
    lineas = [Linea(nombres[de], nombres[a], rotulo, estilo) for estilo, de, rotulo, a in _TRAZO.findall(dibujo)]
    # Lo que quede sin leer es algo que la prueba no estaría mirando.
    leidas = len(nodos) + len(notas), len(lineas)
    assert (dibujo.count(r"\node"), len(re.findall(r"\\(?:draw|path|fill)\b", dibujo))) == leidas, "algo sin leer"
    leyenda = re.search(r"\\caption\[[^\]]*\]\{(.*)\}\s*\\label", texto, re.S).group(1)
    return Figura(nodos, notas, lineas, " ".join(leyenda.split()))


ILUSTRA = {}


def ilustra(etiqueta):
    """Registra la comprobación de una figura: recibe la Figura y falla si no es la del código."""
    def registrar(comprobar):
        ILUSTRA[etiqueta] = comprobar
        return comprobar
    return registrar


@pytest.fixture(autouse=True)
def _con_los_ejemplos(monkeypatch):
    monkeypatch.syspath_prepend(str(LIBRO / "code" / "python"))


@ilustra("fig:mezcla")
def _mezcla(figura):
    from mezcla import ordenar_mezcla

    pisos = {}
    for rotulo, (x, y) in sorted(figura.nodos.items(), key=lambda n: n[1]):
        pisos.setdefault(y, []).append(json.loads(rotulo))
    arriba, mitades, sueltos, pares, abajo = (pisos[y] for y in sorted(pisos, reverse=True))
    assert (mitades, sueltos) == ([arriba[0][:2], arriba[0][2:]], [[x] for x in arriba[0]])
    assert (pares, abajo) == ([ordenar_mezcla(m) for m in mitades], [ordenar_mezcla(arriba[0])])
    assert str(arriba[0]) in figura.leyenda
    altos = sorted(pisos, reverse=True)
    for linea in figura.lineas:
        de, a = (altos.index(figura.nodos[n][1]) for n in (linea.de, linea.a))
        assert a == de + 1 and ("dashed" in linea.estilo) == (de < 2)  # las cortadas parten, las enteras juntan
        # Lo que se parte contiene a sus pedazos, y lo que se junta sale de ellos.
        grande, chico = (linea.de, linea.a) if de < 2 else (linea.a, linea.de)
        assert set(json.loads(chico)) <= set(json.loads(grande))
    assert len(figura.lineas) == 12
    # Cada lista está centrada sobre sus dos pedazos, o bajo ellos.
    for rotulo in (str(arriba[0]), *map(str, mitades), *map(str, pares), str(abajo[0])):
        vecinos = [l.a if l.de == rotulo else l.de for l in figura.lineas if rotulo in (l.de, l.a)]
        pedazos = [figura.nodos[v][0] for v in vecinos if len(json.loads(v)) < len(json.loads(rotulo))]
        assert len(pedazos) == 2 and sum(pedazos) / 2 == figura.nodos[rotulo][0]


@ilustra("fig:metro")
def _metro(figura):
    from grafos import METRO, distancias

    assert set(figura.nodos) == set(METRO)
    assert sorted(tuple(sorted((l.de, l.a))) for l in figura.lineas) == sorted(
        {tuple(sorted((a, b))) for a in METRO for b in METRO[a]})
    rotulo_en = {x: texto for (x, _), texto in figura.notas.items()}
    d = distancias(METRO, "Plaza")
    assert {n: rotulo_en[x] for n, (x, _) in figura.nodos.items()} == {
        n: f"distancia {d[n]}" if n in d else "no se llega" for n in METRO}


@ilustra("fig:arbol")
def _arbol(figura):
    from arbol import ArbolBusqueda

    orden, altura = re.search(r"insertar (.*?), en ese orden, .*? altura (\d+)", figura.leyenda).groups()
    datos = [int(n) for n in re.findall(r"\d+", orden)]
    arbol = ArbolBusqueda(datos)
    assert datos == [8, 3, 10, 1, 6, 14, 4] and int(altura) == arbol.altura()

    def aristas(nodo):
        for hijo in filter(None, (nodo.izquierda, nodo.derecha)):
            yield nodo.dato, hijo.dato
            yield from aristas(hijo)

    lugar = {int(n): xy for n, xy in figura.nodos.items()}
    assert sorted((int(l.de), int(l.a)) for l in figura.lineas) == sorted(aristas(arbol.raiz))
    # De izquierda a derecha se leen en orden, y todos los pisos tienen el mismo alto.
    assert sorted(lugar, key=lugar.get) == list(arbol)
    assert {round(lugar[a][1] - lugar[b][1], 6) for a, b in aristas(arbol.raiz)} == {1.2}


@ilustra("fig:minutos")
def _minutos(figura):
    from dijkstra import MINUTOS, camino, dijkstra

    assert set(figura.nodos) == set(MINUTOS)
    assert sorted((*sorted((l.de, l.a)), int(l.rotulo)) for l in figura.lineas) == sorted(
        (a, b, m) for a in MINUTOS for b, m in MINUTOS[a].items() if a < b)
    # Los tramos gruesos son el camino que da el código, y suman lo que dice la leyenda.
    distancia, anterior = dijkstra(MINUTOS, "Plaza")
    paradas = camino(anterior, "Estadio")
    gruesos = {}
    for l in figura.lineas:
        ancho = re.search(r"line width=([\d.]+)pt", l.estilo)
        if ancho:
            assert float(ancho.group(1)) >= 1.2  # los demás van a 0.4pt
            gruesos[l.de] = l.a
    assert gruesos == dict(zip(paradas, paradas[1:]))
    assert f"De Plaza a Estadio, lo más corto son {distancia['Estadio']} minutos" in figura.leyenda


def test_cada_figura_del_libro_tiene_su_comprobacion():
    assert set(_figuras()) == set(ILUSTRA)


@pytest.mark.parametrize("etiqueta", sorted(ILUSTRA))
def test_la_figura_es_la_del_codigo(etiqueta):
    ILUSTRA[etiqueta](interpretar(_figuras()[etiqueta]))


def _con_otro_rotulo(texto):
    return re.sub(r"(\\node\[nodo\] \(\w+\) at \([^)]*\) \{)[^{}]*\}", r"\1[99]}", texto, count=1)


def _con_un_nodo_corrido(texto):
    # El último nodo con nombre, a la izquierda de todo.
    *_, ultimo = re.finditer(rf"\\node\[nodo\] \(\w+\) at \(({_NUMERO}),", texto)
    return texto[:ultimo.start(1)] + "-9" + texto[ultimo.end(1):]


def _con_una_linea_menos(texto):
    return re.sub(r"(\\foreach \\de/\\a[^{]*\{)[^,}]*, ", r"\1", texto, count=1)


def _con_un_nodo_de_mas(texto):
    return texto.replace(r"\end{tikzpicture}", r"\node[nodo] (zz) at (20, -20) {zz}; \end{tikzpicture}")


def _con_un_dibujo_que_no_se_sabe_leer(texto):
    return texto.replace(r"\end{tikzpicture}", r"\draw (0, 0) circle (1); \end{tikzpicture}")


# En un mapa de tramos con largo el lugar de cada estación no dice nada: correrla no es un error.
SIN_LUGAR = {"fig:minutos"}


ROTURAS = [_con_otro_rotulo, _con_un_nodo_corrido, _con_una_linea_menos, _con_un_nodo_de_mas,
           _con_un_dibujo_que_no_se_sabe_leer]


@pytest.mark.parametrize("etiqueta, romper", [
    pytest.param(e, f, id=f"{e}-{f.__name__.lstrip('_')}")
    for e in sorted(ILUSTRA) for f in ROTURAS if not (f is _con_un_nodo_corrido and e in SIN_LUGAR)])
def test_una_figura_rota_no_pasa(etiqueta, romper):
    # La prueba de la prueba: sin esto, una comprobación floja se ve igual que una buena.
    sana = _figuras()[etiqueta]
    rota = romper(sana)
    assert rota != sana
    with pytest.raises((AssertionError, KeyError, ValueError)):
        ILUSTRA[etiqueta](interpretar(rota))


def test_toda_figura_y_tabla_se_nombra_en_el_texto():
    # Los flotantes se corren de página: si nadie los nombra, el lector no sabe cuándo mirarlos.
    texto = "".join(r.read_text(encoding="utf-8") for r in CAPITULOS)
    etiquetas = re.findall(r"\\label\{((?:fig|tab):[^}]+)\}", texto)
    assert etiquetas and [e for e in etiquetas if f"\\ref{{{e}}}" not in texto] == []
