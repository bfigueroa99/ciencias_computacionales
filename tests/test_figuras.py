"""Las figuras del libro contra el código que ilustran.

Se dibujan a mano con TikZ, así que nada impide que queden distintas. `interpretar` saca del .tex lo que ve
el lector (rótulos, lugares, notas, líneas y leyenda) y rechaza lo que no sabe leer, para que nada quede sin
revisar. Cada figura se declara con `@ilustra` y compara todo eso con lo que da el código.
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
    finales: set  # rótulos de los nodos sin caja
    barras: dict  # rótulo -> Barra
    casillas: dict  # (x, y) -> Casilla


class Barra(NamedTuple):
    desde: float
    hasta: float
    y: float
    elegida: bool


class Casilla(NamedTuple):
    rotulo: str
    elegida: bool


_NUMERO = r"-?\d+(?:\.\d+)?"
_LUGAR = rf"\((?P<x>{_NUMERO}), (?P<y>{_NUMERO})\)"
# Las órdenes que se saben leer: un nodo con nombre, una nota suelta, una línea entre dos nodos, una barra y una casilla.
_NODO = re.compile(rf"\\node\[nodo(?P<final>, final)?\] \((?P<nombre>\w+)\) at {_LUGAR} \{{(?P<rotulo>[^{{}}]*)\}};")
_NOTA = re.compile(rf"\\node\[nota(?:, anchor=\w+)?\] at {_LUGAR} \{{(?P<rotulo>[^{{}}]*)\}};")
_LINEA = re.compile(r"\\draw\[(?P<estilo>[^\]]*)\] \((?P<de>\w+)\) -- (?:node\[largo\] \{(?P<rotulo>[^{}]*)\} )?\((?P<a>\w+)\);")
_BARRA = re.compile(rf"\\draw\[barra(?P<elegida>, elegida)?\] \((?P<desde>{_NUMERO}), (?P<y>{_NUMERO})\) rectangle "
                    rf"node \{{(?P<rotulo>[^{{}}]*)\}} \((?P<hasta>{_NUMERO}), (?P<y2>{_NUMERO})\);")
_CASILLA = re.compile(rf"\\node\[casilla(?P<elegida>, elegida)?\] at {_LUGAR} \{{(?P<rotulo>[^{{}}]*)\}};")
ORDENES = (_NODO, _NOTA, _LINEA, _BARRA, _CASILLA)
_CICLO = re.compile(r"\\foreach (?P<variables>[\\\w/]+) in \{(?P<valores>[^{}]*)\}\s*(?P<cuerpo>\\(?:node|draw)[^;]*;)")


def _sin_comentarios(ruta):
    return re.sub(r"(?<!\\)%.*", "", ruta.read_text(encoding="utf-8"))


def _entornos(nombre):
    return [e for ruta in CAPITULOS for e in re.findall(
        rf"\\begin\{{{nombre}\}}.*?\\end\{{{nombre}\}}", _sin_comentarios(ruta), re.S)]


def _figuras():
    """{etiqueta: texto del entorno figure}, sin comentarios."""
    return {re.search(r"\\label\{([^}]+)\}", f).group(1): f for f in _entornos("figure")}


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
    dibujo, = re.findall(r"\\begin\{tikzpicture\}(?:\[.*\]\n)?(.*?)\\end\{tikzpicture\}", texto, re.S)
    dibujo = _desplegar(dibujo)
    nodos, notas, nombres, finales = {}, {}, {}, set()
    for m in _NODO.finditer(dibujo):
        lugar = float(m["x"]), float(m["y"])
        assert m["rotulo"] not in nodos, f"rótulo repetido: {m['rotulo']}"
        assert all(abs(lugar[0] - x) >= 2 or abs(lugar[1] - y) >= 1 for x, y in nodos.values()), f"{m['rotulo']} tapa a otro"
        nodos[m["rotulo"]] = lugar
        nombres[m["nombre"]] = m["rotulo"]
        if m["final"]:
            finales.add(m["rotulo"])
    for m in _NOTA.finditer(dibujo):
        lugar = float(m["x"]), float(m["y"])
        assert lugar not in notas, f"dos notas en {lugar}"
        notas[lugar] = m["rotulo"]
    barras = {}
    for m in _BARRA.finditer(dibujo):
        assert m["rotulo"] not in barras and round(float(m["y2"]) - float(m["y"]), 6) == 0.6, f"barra repetida o de otro alto: {m['rotulo']}"
        barras[m["rotulo"]] = Barra(float(m["desde"]), float(m["hasta"]), float(m["y"]), bool(m["elegida"]))
    casillas = {}
    for m in _CASILLA.finditer(dibujo):
        lugar = float(m["x"]), float(m["y"])
        assert lugar not in casillas, f"dos casillas en {lugar}"
        casillas[lugar] = Casilla(m["rotulo"], bool(m["elegida"]))
    lineas = [Linea(nombres[m["de"]], nombres[m["a"]], m["rotulo"] or "", m["estilo"]) for m in _LINEA.finditer(dibujo)]
    # Lo que quede sin leer es algo que nadie estaría revisando.
    for orden in ORDENES:
        dibujo = orden.sub("", dibujo)
    assert not dibujo.strip(), f"la prueba no sabe leer: {dibujo.strip()}"
    leyenda = re.search(r"\\caption\[[^\]]*\]\{(.*)\}\s*\\label", texto, re.S).group(1)
    return Figura(nodos, notas, lineas, " ".join(leyenda.split()), finales, barras, casillas)


ILUSTRA = {}


def ilustra(etiqueta, con_finales=False, con_barras=False, con_casillas=False):
    """Registra la comprobación de una figura: recibe la Figura y falla si no es la del código."""
    def registrar(comprobar):
        def comprobar_todo(figura):
            assert con_finales or not figura.finales, "nodos sin caja que nadie revisa"
            assert con_barras or not figura.barras, "barras que nadie revisa"
            assert con_casillas or not figura.casillas, "casillas que nadie revisa"
            comprobar(figura)
        ILUSTRA[etiqueta] = comprobar_todo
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
    altos = sorted(pisos, reverse=True)
    [entera], mitades, sueltos, pares, [ordenada] = (pisos[y] for y in altos)
    assert (mitades, sueltos) == ([entera[:2], entera[2:]], [[x] for x in entera])
    assert (pares, ordenada) == ([ordenar_mezcla(m) for m in mitades], ordenar_mezcla(entera))
    # Las cortadas parten y las enteras juntan, siempre hacia abajo.
    a, (b1, b2), (c1, c2, c3, c4), (d1, d2), e = entera, mitades, sueltos, pares, ordenada
    parte = [(a, b1), (a, b2), (b1, c1), (b1, c2), (b2, c3), (b2, c4)]
    junta = [(c1, d1), (c2, d1), (c3, d2), (c4, d2), (d1, e), (d2, e)]
    assert figura.lineas == [Linea(str(x), str(y), "", "arista, dashed, ->") for x, y in parte] + [
        Linea(str(x), str(y), "", "arista, ->") for x, y in junta]
    # Cada lista está centrada sobre sus dos pedazos, o bajo ellos, y cada nota entre los pisos que explica.
    centro = {n: x for n, (x, _) in figura.nodos.items()}
    for grande, p, q in ((a, b1, b2), (b1, c1, c2), (b2, c3, c4), (d1, c1, c2), (d2, c3, c4), (e, d1, d2)):
        assert (centro[str(p)] + centro[str(q)]) / 2 == centro[str(grande)]
    assert {x for x, _ in figura.notas} == {4.2} and max(centro.values()) == 3  # a la derecha del dibujo
    assert {round(y, 6): texto for (_, y), texto in figura.notas.items()} == dict(zip((round((y + z) / 2, 6) for y, z in zip(altos, altos[1:])), (
        "se parte", "se vuelve a partir", "se mezcla de a pares", "se mezcla lo que quedó"), strict=True))
    assert figura.leyenda == (rf"La mezcla ordena \texttt{{{entera}}}: las flechas cortadas parten y las enteras "
                              "juntan en orden.")


@ilustra("fig:metro")
def _metro(figura):
    from grafos import METRO, distancias

    assert set(figura.nodos) == set(METRO)
    assert sorted(tuple(sorted((l.de, l.a))) for l in figura.lineas) == sorted(
        {tuple(sorted((a, b))) for a in METRO for b in METRO[a]})
    assert {(l.rotulo, l.estilo) for l in figura.lineas} == {("", "arista")}
    d = distancias(METRO, "Plaza")
    columna = {x: f"distancia {d[n]}" if n in d else "no se llega" for n, (x, _) in figura.nodos.items()}
    assert figura.notas == {(x, -2): texto for x, texto in columna.items()}
    assert {n: columna[x] for n, (x, _) in figura.nodos.items()} == {
        n: f"distancia {d[n]}" if n in d else "no se llega" for n in METRO}
    assert [columna[x] for x in sorted(columna)] == sorted(columna.values())  # de izquierda a derecha
    assert all(abs(y) <= 1 for _, y in figura.nodos.values())  # sobre sus notas
    assert max(d, key=d.get) == "Estadio" and set(METRO) - set(d) == {"Isla"} and METRO["Isla"] == []
    assert figura.leyenda == ("El metro del ejemplo, ordenado por capas: de Plaza a Estadio, cada columna está una "
                              "arista más lejos. Isla no tiene tramos y no se llega.")


@ilustra("fig:malla")
def _malla(figura):
    from requisitos import MALLA, semestres

    assert sorted(figura.lineas) == sorted(
        Linea(previo, curso, "", "arista, ->") for curso in MALLA for previo in MALLA[curso])
    semestre = semestres(MALLA)
    columnas = {x: f"semestre {semestre[curso]}" for curso, (x, _) in figura.nodos.items()}
    assert {curso: columnas[x] for curso, (x, _) in figura.nodos.items()} == {
        curso: f"semestre {s}" for curso, s in semestre.items()}
    assert figura.notas == {(x, -2): texto for x, texto in columnas.items()}
    assert [columnas[x] for x in sorted(columnas)] == sorted(columnas.values())  # de izquierda a derecha
    assert all(abs(y) <= 1 for _, y in figura.nodos.values())  # sobre sus notas
    assert figura.leyenda == ("La malla del ejemplo. Cada flecha va de un requisito al curso que lo pide, y cada curso "
                              "está en el primer semestre en que se puede tomar.")


@ilustra("fig:arbol")
def _arbol(figura):
    from arbol import ArbolBusqueda
    from test_arbol import DEL_LIBRO

    arbol = ArbolBusqueda(DEL_LIBRO)
    *primeros, ultimo = DEL_LIBRO
    assert figura.leyenda == (rf"Al insertar {', '.join(map(str, primeros))} y {ultimo}, en ese orden, queda este árbol, "
                              rf"de altura {arbol.altura()} (sección~\ref{{sec:altura}}).")

    def aristas(nodo):
        for hijo in filter(None, (nodo.izquierda, nodo.derecha)):
            yield nodo.dato, hijo.dato
            yield from aristas(hijo)

    lugar = {int(n): xy for n, xy in figura.nodos.items()}
    assert sorted((int(l.de), int(l.a)) for l in figura.lineas) == sorted(aristas(arbol.raiz))
    assert {(l.rotulo, l.estilo) for l in figura.lineas} == {("", "arista")} and not figura.notas
    # De izquierda a derecha se leen en orden, y todos los pisos tienen el mismo alto.
    assert sorted(lugar, key=lugar.get) == list(arbol)
    assert {round(lugar[a][1] - lugar[b][1], 6) for a, b in aristas(arbol.raiz)} == {1.2}


@ilustra("fig:prefijos")
def _prefijos(figura):
    from prefijos import Prefijos
    from test_prefijos import DEL_LIBRO

    def recorrer(escrito, nodo):
        lugar = figura.nodos[escrito or "nada"]
        if nodo.termina:
            palabras[escrito] = (round(lugar[0] + 0.6, 6), lugar[1])
        for letra, hijo in nodo.hijos.items():
            assert figura.nodos[escrito + letra][1] == round(lugar[1] - 1.4, 6)  # una letra, un piso
            pasos.append(Linea(escrito or "nada", escrito + letra, "", "arista"))
            recorrer(escrito + letra, hijo)

    palabras, pasos = {}, []
    recorrer("", Prefijos(DEL_LIBRO).raiz)
    assert sorted(figura.lineas) == sorted(pasos) and len(figura.nodos) == len(pasos) + 1
    assert figura.notas == {lugar: "palabra" for lugar in palabras.values()}
    # De izquierda a derecha, en orden alfabético: así sale al completar.
    por_piso = sorted(figura.nodos.items(), key=lambda n: (-n[1][1], n[1][0]))
    assert [n for n, _ in por_piso] == sorted(figura.nodos, key=lambda n: (0 if n == "nada" else len(n), n))
    *primeras, ultima = (rf"\emph{{{p}}}" for p in DEL_LIBRO)
    assert figura.leyenda == (f"El árbol con {', '.join(primeras)} y {ultima}. En cada nodo, lo que se lleva escrito al llegar "
                              "a él (en la raíz, nada); el árbol guarda solo la última letra.")


@ilustra("fig:minutos")
def _minutos(figura):
    from dijkstra import MINUTOS, camino, dijkstra

    distancia, anterior = dijkstra(MINUTOS, "Plaza")
    paradas = camino(anterior, "Estadio")
    por_el_camino = set(zip(paradas, paradas[1:]))
    # Los tramos gruesos son el camino que da el código, y suman lo que dice la leyenda.
    esperadas = [(a, b, str(m), "arista, line width=1.6pt" if {(a, b), (b, a)} & por_el_camino else "arista")
                 for a in MINUTOS for b, m in MINUTOS[a].items() if a < b]
    assert sorted((*sorted((l.de, l.a)), l.rotulo, l.estilo) for l in figura.lineas) == sorted(esperadas)
    assert set(figura.nodos) == set(MINUTOS) and not figura.notas
    assert figura.leyenda == (f"Un metro con los minutos de cada tramo. De Plaza a Estadio, lo más corto son "
                              f"{distancia['Estadio']} minutos: los tramos gruesos.")


@ilustra("fig:decisiones", con_finales=True)
def _decisiones(figura):
    from itertools import permutations

    from conteo import cota_de_comparaciones

    hijos = {}
    for linea in figura.lineas:
        assert linea.estilo == "arista" and (linea.de, linea.rotulo) not in hijos
        hijos[linea.de, linea.rotulo] = linea.a
        # hacia abajo, el sí a la izquierda y el no a la derecha
        (x, y), (x2, y2) = figura.nodos[linea.de], figura.nodos[linea.a]
        assert y2 == round(y - 1.8, 6) and (x2 < x if linea.rotulo == "sí" else x2 > x)
    raiz, = set(figura.nodos) - set(hijos.values())

    def de_izquierda_a_derecha(nodo):
        if nodo in figura.finales:
            return [nodo]
        return de_izquierda_a_derecha(hijos[nodo, "sí"]) + [nodo] + de_izquierda_a_derecha(hijos[nodo, "no"])

    en_orden = de_izquierda_a_derecha(raiz)
    assert en_orden == sorted(en_orden, key=lambda nodo: figura.nodos[nodo][0])  # ninguna rama cruza a otra
    preguntas = {}
    for valores in permutations((1, 2, 3)):
        valor = dict(zip("abc", valores))
        nodo, cuantas = raiz, 0
        while nodo not in figura.finales:  # se contesta con los valores y se baja
            (x, y), = re.findall(r"^¿\$([abc]) < ([abc])\$\?$", nodo)
            nodo, cuantas = hijos[nodo, "sí" if valor[x] < valor[y] else "no"], cuantas + 1
        assert nodo == f"${', '.join(sorted(valor, key=valor.get))}$"
        preguntas[nodo] = cuantas
    assert set(preguntas) == figura.finales and len(figura.nodos) == 11 and not figura.notas
    assert sorted(preguntas.values()) == [2, 2, 3, 3, 3, 3] and max(preguntas.values()) == cota_de_comparaciones(3)
    assert figura.leyenda == ("Ordenar $a$, $b$ y $c$ comparando. Abajo, cada orden de menor a mayor. Dos se saben con "
                              "dos preguntas; los otros cuatro necesitan tres.")


@ilustra("fig:charlas", con_barras=True)
def _charlas(figura):
    from charlas import CHARLAS, elegir

    assert not figura.nodos and not figura.lineas
    assert sorted(figura.barras) == sorted(n for n, _, _ in CHARLAS)
    horas = {x: int(h) for (x, _), h in figura.notas.items()}  # el eje: una hora cada 1,2
    assert horas == {round(1.2 * i, 6): 9 + i for i in range(10)} and len({y for _, y in figura.notas}) == 1
    assert [(n, horas[b.desde], horas[b.hasta]) for n, b in sorted(figura.barras.items())] == CHARLAS
    assert {n for n, b in figura.barras.items() if b.elegida} == set(elegir(CHARLAS))
    # Una por fila, en el orden de la lista, sobre el eje.
    assert [figura.barras[n].y for n, _, _ in CHARLAS] == [0, -0.8, -1.6, -2.4, -3.2]
    assert {y for _, y in figura.notas} == {-3.6}
    assert figura.leyenda == ("Las charlas del ejemplo y sus horas. En gris, las tres que elige el algoritmo: la que "
                              "termina antes entre las que caben, cada vez.")


@ilustra("fig:monticulo")
def _monticulo(figura):
    from monticulo import Monticulo

    datos = Monticulo([5, 8, 3, 9, 1, 7])._datos
    lugar = [figura.nodos[str(x)] for x in datos]
    assert len(figura.nodos) == len(datos)
    # La posición de cada uno, bajo su nodo.
    assert figura.notas == {(x, round(y - 0.6, 6)): str(i) for i, (x, y) in enumerate(lugar)}
    assert figura.lineas == [Linea(str(datos[(i - 1) // 2]), str(datos[i]), "", "arista") for i in range(1, len(datos))]
    # Nivel por nivel y de izquierda a derecha, en el orden de la lista.
    assert sorted(lugar, key=lambda xy: (-xy[1], xy[0])) == lugar
    assert all((lugar[i][0] < lugar[(i - 1) // 2][0]) == (i % 2 == 1) for i in range(1, len(datos)))
    assert figura.leyenda == rf"El montículo \texttt{{{datos}}}. Bajo cada nodo, su posición en la lista."


@ilustra("fig:edicion", con_casillas=True)
def _edicion(figura):
    from edicion import alinear, tabla_de_edicion

    a, b = "casa", "calle"
    camino = {(0, 0)}
    i = j = 0
    for x, y in alinear(a, b):
        i, j = i + len(x), j + len(y)
        camino.add((i, j))
    # Una columna por comienzo de b y una fila por comienzo de a, de arriba abajo.
    assert figura.casillas == {
        (j, round(-0.6 * i, 6)): Casilla(str(cambios), (i, j) in camino)
        for i, fila in enumerate(tabla_de_edicion(a, b)) for j, cambios in enumerate(fila)}
    assert figura.notas == {(j, 0.7): letra for j, letra in enumerate(["nada", *b])} | {
        (-1, round(-0.6 * i, 6)): letra for i, letra in enumerate(["nada", *a])}
    assert not figura.nodos and not figura.lineas
    assert figura.leyenda == (rf"De \emph{{{a}}}, a la izquierda, a \emph{{{b}}}, arriba. Cada casilla dice cuántos cambios "
                              f"separan los dos comienzos. En gris, el camino que llega a los {tabla_de_edicion(a, b)[-1][-1]}.")


@ilustra("fig:laberinto", con_casillas=True)
def _laberinto(figura):
    from laberinto import MAPA, buscar, pasos_desde, salir

    pasos, camino = pasos_desde(MAPA, buscar(MAPA, "E")), salir(MAPA)
    assert figura.casillas == {
        (c, round(-0.6 * f, 6)): Casilla(r"\#" if letra == "#" else str(pasos[f, c]), (f, c) in camino)
        for f, fila in enumerate(MAPA) for c, letra in enumerate(fila)}
    assert not figura.nodos and not figura.lineas and not figura.notas
    alto, ancho = len(MAPA) - 1, len(MAPA[0]) - 1
    assert camino[-1] == (alto, ancho)
    assert f"La salida, abajo a la derecha, está a {len(camino) - 1}." in " ".join(map(_sin_comentarios, CAPITULOS))
    assert figura.leyenda == (r"El laberinto del ejemplo. Cada número dice a cuántos pasos está de la entrada, que es el 0, y "
                              r"\texttt{\#} es muro. En gris, un camino más corto hasta la salida.")


def test_cada_figura_del_libro_tiene_su_comprobacion():
    assert set(_figuras()) == set(ILUSTRA)
    assert len(_entornos("tikzpicture")) == len(ILUSTRA)  # ninguna suelta, fuera de un figure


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
    return re.sub(r"\\draw[^;]*;", "", _desplegar(texto), count=1)


def _con(orden):
    return lambda texto: texto.replace(r"\end{tikzpicture}", orden + r"\end{tikzpicture}")


def _con_otra_leyenda(texto):
    return re.sub(r"(\\caption\[[^\]]*\]\{)", r"\1No: ", texto)


def _con_otra_linea(texto):
    return texto.replace(r"\draw[arista", r"\draw[arista, ultra thick", 1)


# En un mapa de tramos con largo el lugar de cada estación no dice nada: correrla no es un error.
SIN_LUGAR = {"fig:minutos"}


# Una figura de barras no tiene nodos ni líneas: se rompe por sus barras.
CON_BARRAS = {"fig:charlas"}


ROTURAS_DE_BARRAS = {
    "barra corrida": lambda texto: texto.replace("/7.2/10.8/", "/7.2/9.6/"),
    "otra elegida": lambda texto: texto.replace("[barra, elegida]", "[barra]"),
    "barra de más": _con(r"\draw[barra] (0, -20) rectangle node {Z} (1.2, -19.4);"),
    "otro nombre": lambda texto: texto.replace("Bases/", "Bases y más/"),
    "otra hora": lambda texto: texto.replace("0/9,", "0/8,"),
}


# Y una de casillas, por sus casillas.
CON_CASILLAS = {"fig:edicion", "fig:laberinto"}


ROTURAS_DE_CASILLAS = {
    "otro número": lambda texto: re.sub(r"(\d)/\d", r"\1/77", texto, count=1),
    "otro camino": lambda texto: texto.replace("[casilla, elegida]", "[casilla]", 1),
    "casilla corrida": lambda texto: texto.replace("(\\x, -2.4)", "(\\x, -3)"),
    "casilla de más": _con(r"\node[casilla] at (20, -20) {9};"),
    "casilla de menos": lambda texto: re.sub(r"\{\d/[^,{}]+, ", "{", texto, count=1),
}


ROTURAS = {
    "otro rótulo": _con_otro_rotulo,
    "nodo corrido": _con_un_nodo_corrido,
    "línea de menos": _con_una_linea_menos,
    "otro grosor": _con_otra_linea,
    "nodo sin caja": lambda texto: texto.replace(r"\node[nodo]", r"\node[nodo, final]", 1),
    "otra leyenda": _con_otra_leyenda,
    "nodo de más": _con(r"\node[nodo] (zz) at (20, -20) {99};"),
    "nota de más": _con(r"\node[nota] at (20, -20) {99};"),
    "nodo sin nombre": _con(r"\node[nodo] at (20, -20) {99};"),
    "dibujo que no se sabe leer": _con(r"\filldraw (0, 0) circle (1);"),
}


@pytest.mark.parametrize("etiqueta, romper", [
    pytest.param(e, f, id=f"{e}: {como}") for e in sorted(ILUSTRA) for como, f in ROTURAS.items()
    if not (como == "nodo corrido" and e in SIN_LUGAR)
    and not (e in CON_CASILLAS and como == "línea de menos")
    and not (e in CON_BARRAS | CON_CASILLAS and como in ("otro rótulo", "nodo corrido", "otro grosor", "nodo sin caja"))
] + [pytest.param(e, f, id=f"{e}: {como}") for e in sorted(CON_BARRAS) for como, f in ROTURAS_DE_BARRAS.items()]
  + [pytest.param(e, f, id=f"{e}: {como}") for e in sorted(CON_CASILLAS) for como, f in ROTURAS_DE_CASILLAS.items()])
def test_una_figura_rota_no_pasa(etiqueta, romper):
    # La prueba de la prueba: sin esto, una comprobación floja se ve igual que una buena.
    sana = _figuras()[etiqueta]
    rota = romper(sana)
    assert rota != sana
    with pytest.raises((AssertionError, KeyError, ValueError)):
        ILUSTRA[etiqueta](interpretar(rota))


def test_el_readme_nombra_las_ordenes_que_se_saben_leer():
    texto = (LIBRO / "README.md").read_text(encoding="utf-8")
    ordenes = re.findall(r"`(\\(?:node|draw)[^`]*;)`", texto)
    for letra, numero in (("(x, y)", "(0, 0)"), ("(x2, y2)", "(1, 0.6)")):
        ordenes = [o.replace(letra, numero) for o in ordenes]
    assert [[patron for patron in ORDENES if patron.fullmatch(o)] for o in ordenes] == [[patron] for patron in ORDENES]
    cuantas = {4: "cuatro", 5: "cinco", 6: "seis"}[len(ORDENES)]
    assert f"sabe leer {cuantas} órdenes" in " ".join(texto.split())


def test_toda_figura_y_tabla_se_nombra_en_el_texto():
    # Los flotantes se corren de página: si nadie los nombra, el lector no sabe cuándo mirarlos.
    flotantes = _entornos("figure") + _entornos("table")
    etiquetas = [e for f in flotantes for e in re.findall(r"\\label\{([^}]+)\}", f)]
    assert flotantes and len(etiquetas) == len(flotantes)
    texto = "".join(map(_sin_comentarios, CAPITULOS))
    assert [e for e in etiquetas if f"\\ref{{{e}}}" not in texto] == []
