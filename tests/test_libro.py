"""Chequeos del libro LaTeX. Casi todos son estáticos y corren sin TeX instalado (algunos compilan un ejemplo mínimo).

No reemplazan compilar el PDF, pero atrapan lo que más se rompe al agregar notas:
archivos incluidos que no existen, entornos sin cerrar, llaves desbalanceadas,
etiquetas repetidas y código de ejemplo que el libro ya no muestra.

Correr desde la raíz del repo:  python3 -m pytest
"""

import ast
import builtins
import keyword
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

LIBRO = Path(__file__).resolve().parent.parent / "book"
TEX = sorted(LIBRO.rglob("*.tex"))
CODIGO = LIBRO / "code"

# Entornos cuyo contenido es literal: dentro no se cuentan llaves ni entornos.
LITERALES = ("lstlisting", "verbatim", "minted")


def sin_comentarios(linea):
    # Un % sin barra invertida antes inicia un comentario.
    return re.split(r"(?<!\\)%", linea, maxsplit=1)[0]


def lineas_de_codigo_tex(ruta):
    """Líneas de un .tex sin comentarios ni el interior de entornos literales."""
    dentro = None
    for numero, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
        if dentro:
            if re.search(r"\\end\{" + dentro + r"\}", linea):
                dentro = None
                yield numero, linea[linea.index("\\end{") :]
            continue
        linea = sin_comentarios(linea)
        abre = re.search(r"\\begin\{(" + "|".join(LITERALES) + r")\}", linea)
        if abre and not re.search(r"\\end\{" + abre.group(1) + r"\}", linea):
            dentro = abre.group(1)
            yield numero, linea[: abre.end()]
            continue
        yield numero, linea


def comandos(nombre):
    """(archivo, línea, argumento) de cada \\nombre{...} o \\nombre[...]{...} del libro."""
    patron = re.compile(r"\\" + re.escape(nombre) + r"(?:\[[^\]]*\])?\{([^}]*)\}")
    for ruta in TEX:
        for numero, linea in lineas_de_codigo_tex(ruta):
            for m in patron.finditer(linea):
                yield ruta, numero, m.group(1)


def test_hay_archivos_tex():
    assert (LIBRO / "main.tex").is_file()
    assert len(TEX) > 1


@pytest.mark.parametrize("comando", ["input", "include"])
def test_input_e_include_apuntan_a_archivos_existentes(comando):
    faltan = []
    for ruta, numero, destino in comandos(comando):
        archivo = LIBRO / destino
        if archivo.suffix != ".tex":
            archivo = archivo.with_name(archivo.name + ".tex")
        if not archivo.is_file():
            faltan.append(f"{ruta.relative_to(LIBRO)}:{numero} -> {destino}")
    assert not faltan, "No existen: " + ", ".join(faltan)


def test_lstinputlisting_apunta_a_archivos_existentes():
    faltan = [
        f"{ruta.relative_to(LIBRO)}:{numero} -> {destino}"
        for ruta, numero, destino in comandos("lstinputlisting")
        if not (LIBRO / destino).is_file()
    ]
    assert not faltan, "No existen: " + ", ".join(faltan)


def test_todo_ejemplo_de_codigo_aparece_en_el_libro():
    """Cada archivo de ejemplo (no de prueba) en book/code se muestra con \\lstinputlisting."""
    mostrados = {(LIBRO / destino).resolve() for _, _, destino in comandos("lstinputlisting")}
    ejemplos = [
        p
        for p in CODIGO.rglob("*")
        if p.is_file()
        and p.suffix in {".py", ".js", ".mjs"}
        and not p.name.startswith("test_")
        and ".test." not in p.name
        and "__pycache__" not in p.parts
    ]
    huerfanos = [str(p.relative_to(LIBRO)) for p in ejemplos if p.resolve() not in mostrados]
    assert not huerfanos, "Ejemplos que el libro no muestra: " + ", ".join(huerfanos)


@pytest.mark.parametrize("ruta", TEX, ids=lambda p: str(p.relative_to(LIBRO)))
def test_entornos_begin_end_balanceados(ruta):
    pila = []
    for numero, linea in lineas_de_codigo_tex(ruta):
        for m in re.finditer(r"\\(begin|end)\{([^}]*)\}", linea):
            tipo, entorno = m.groups()
            if tipo == "begin":
                pila.append((entorno, numero))
            else:
                assert pila, f"línea {numero}: \\end{{{entorno}}} sin \\begin"
                abierto, linea_abierto = pila.pop()
                assert abierto == entorno, (
                    f"línea {numero}: \\end{{{entorno}}} cierra \\begin{{{abierto}}} "
                    f"de la línea {linea_abierto}"
                )
    assert not pila, f"entornos sin cerrar: {pila}"


@pytest.mark.parametrize("ruta", TEX, ids=lambda p: str(p.relative_to(LIBRO)))
def test_llaves_balanceadas(ruta):
    nivel = 0
    for numero, linea in lineas_de_codigo_tex(ruta):
        linea = linea.replace("\\\\", "").replace("\\{", "").replace("\\}", "")
        for caracter in linea:
            if caracter == "{":
                nivel += 1
            elif caracter == "}":
                nivel -= 1
                assert nivel >= 0, f"línea {numero}: '}}' de más"
    assert nivel == 0, f"quedan {nivel} llaves sin cerrar"


def test_etiquetas_no_repetidas():
    vistas = {}
    repetidas = []
    for ruta, numero, etiqueta in comandos("label"):
        lugar = f"{ruta.relative_to(LIBRO)}:{numero}"
        if etiqueta in vistas:
            repetidas.append(f"{etiqueta} ({vistas[etiqueta]} y {lugar})")
        vistas.setdefault(etiqueta, lugar)
    assert not repetidas, "Etiquetas repetidas: " + ", ".join(repetidas)


# ------------------------------------------------------------ contraste del código

def _colores_rgb():
    texto = (LIBRO / "structure" / "preamble.tex").read_text(encoding="utf-8")
    return {
        nombre: tuple(int(x) for x in valores.split(","))
        for nombre, valores in re.findall(r"\\definecolor\{(\w+)\}\{RGB\}\{([\d,\s]+)\}", texto)
    }


def _luminancia(rgb):
    def canal(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (canal(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b):
    """Razón de contraste de WCAG 2.x entre dos colores RGB (de 1 a 21)."""
    claro, oscuro = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (claro + 0.05) / (oscuro + 0.05)


def test_contraste_conocido():
    assert round(contraste((0, 0, 0), (255, 255, 255)), 2) == 21.0
    assert round(contraste((80, 161, 79), (245, 245, 245)), 2) == 2.94  # el verde del hallazgo CIE-3


@pytest.mark.parametrize("color", ["codeComment", "codeKeyword", "codeString", "codeNumber", "secondaryColor"])
def test_el_texto_del_codigo_se_lee_sobre_su_fondo(color):
    # WCAG 1.4.3: texto normal con al menos 4,5:1 contra su fondo (hallazgo CIE-3, issue #7).
    colores = _colores_rgb()
    razon = contraste(colores[color], colores["codeBackground"])
    assert razon >= 4.5, f"{color} {colores[color]} da {razon:.2f}:1 sobre codeBackground"


# ------------------------------------------------------------ cómo abre el PDF

def _hypersetup():
    texto = (LIBRO / "structure" / "preamble.tex").read_text(encoding="utf-8")
    m = re.search(r"\\hypersetup\{(.*?)\n\s*\}", texto, re.S)
    assert m, "el preámbulo no trae \\hypersetup"
    return "\n".join(sin_comentarios(l) for l in m.group(1).splitlines())


def test_el_pdf_no_abre_a_pantalla_completa_y_muestra_los_marcadores():
    # Hallazgo CIE-4 (issue #8): FullScreen desorienta; el índice lateral ayuda a navegar.
    opciones = _hypersetup()
    assert "FullScreen" not in opciones
    assert re.search(r"pdfpagemode\s*=\s*UseOutlines", opciones)


def test_el_pdf_declara_su_idioma():
    # Un lector de pantalla necesita el idioma para pronunciar bien (CIE-4).
    assert re.search(r"pdflang\s*=\s*\{?es", _hypersetup())


# ------------------------------------------------- índices de tablas y figuras

_LISTAS = {"listoftables": "table", "listoffigures": "figure"}


def _flotantes_con_titulo(entorno):
    """Cuántos entornos `entorno` (o `entorno*`) del libro traen \\caption."""
    total = 0
    for ruta in TEX:
        texto = "\n".join(l for _, l in lineas_de_codigo_tex(ruta))
        patron = r"\\begin\{" + entorno + r"\*?\}(.*?)\\end\{" + entorno + r"\*?\}"
        total += sum(1 for m in re.finditer(patron, texto, re.S) if re.search(r"\\caption\s*[\[{]", m.group(1)))
    return total


@pytest.mark.parametrize("lista", sorted(_LISTAS))
def test_un_indice_de_tablas_o_figuras_solo_si_hay_que_listar(lista):
    # Hallazgo CIE-5 (issue #9): un índice sin entradas es una página vacía con título.
    pedidas = [n for r in TEX for n, l in lineas_de_codigo_tex(r) if re.search(r"\\" + lista + r"\b", l)]
    if pedidas:
        assert _flotantes_con_titulo(_LISTAS[lista]) > 0, f"\\{lista} imprime un índice vacío"


def test_los_indices_compilados_no_se_versionan():
    # CIE-5: main.lof y main.lot son auxiliares de la compilación, como el PDF.
    ignorados = (LIBRO / ".gitignore").read_text(encoding="utf-8").split()
    assert "*.lof" in ignorados and "*.lot" in ignorados


# Portada (hallazgo CIE-6, issue #10): un título, un subtítulo y el autor.
PORTADA = LIBRO / "structure" / "titlepage.tex"


def _texto_portada():
    return "\n".join(l for _, l in lineas_de_codigo_tex(PORTADA))


def test_la_portada_no_repite_el_titulo():
    assert _texto_portada().count("Ciencias de la Computación") == 1


def test_la_portada_no_repite_notas_de_estudio_y_guia():
    texto = _texto_portada().lower()
    assert not ("notas de estudio" in texto and "guía de estudio" in texto)


def test_el_interlineado_de_la_portada_no_aprieta_el_titulo():
    # \fontsize{tamaño}{interlineado}: el interlineado no aprieta y, por tamaño, es uno solo.
    medidas = re.findall(r"\\fontsize\{([\d.]+)\}\{([\d.]+)\}", _texto_portada())
    assert medidas
    for tamano, interlineado in medidas:
        assert float(interlineado) >= 1.2 * float(tamano), (tamano, interlineado)
    por_tamano = {}
    for tamano, interlineado in medidas:
        por_tamano.setdefault(tamano, set()).add(interlineado)
    assert all(len(v) == 1 for v in por_tamano.values()), por_tamano


# Diseño de página: geometry sin medidas que se pisen y con lugar para el encabezado.
PREAMBULO = LIBRO / "structure" / "preamble.tex"
PT = {"pt": 1, "bp": 72.27 / 72, "mm": 72.27 / 25.4, "cm": 72.27 / 2.54, "in": 72.27}


def _opciones_geometry():
    texto = "\n".join(l for _, l in lineas_de_codigo_tex(PREAMBULO))
    crudas = re.findall(r"\\usepackage\[((?:[^\[\]]|\{[^{}]*\})*)\]\{geometry\}", texto)
    crudas += re.findall(r"\\geometry\s*\{((?:[^{}]|\{[^{}]*\})*)\}", texto)
    assert crudas, "geometry no tiene opciones"
    opciones = {}
    for parte in re.split(r",(?![^{]*\})", ",".join(crudas)):
        if "=" in parte:
            clave, valor = parte.split("=", 1)
            opciones[clave.strip()] = valor.strip()
    return opciones


def _ambos_lados(opciones, lado_a, lado_b, ejes):
    if ({"margin"} | ejes) & opciones.keys():
        return True
    return bool({lado_a, f"{lado_a[0]}margin"} & opciones.keys()) and bool(
        {lado_b, f"{lado_b[0]}margin"} & opciones.keys()
    )


def test_geometry_no_sobreespecifica_la_pagina():
    # Con los dos márgenes de un eje fijados, el ancho (o alto) sobra y geometry lo ignora con un aviso.
    o = _opciones_geometry()
    if _ambos_lados(o, "left", "right", {"hmargin"}):
        assert not {"total", "body", "text", "width", "textwidth", "hscale"} & o.keys()
    if _ambos_lados(o, "top", "bottom", {"vmargin"}):
        assert not {"total", "body", "text", "height", "textheight", "vscale"} & o.keys()


def test_el_encabezado_tiene_su_alto():
    # fancyhdr pide al menos 15,35pt con letra de 12pt; con 12pt (por omisión) avisa en cada página.
    alto = _opciones_geometry().get("headheight", "")
    medida = re.fullmatch(r"([\d.]+)\s*(pt|bp|mm|cm|in)", alto)
    assert medida and float(medida.group(1)) * PT[medida.group(2)] >= 15.4, alto


# ------------------------------------------------- líneas de código partidas

def _estilo_del_codigo():
    texto = (LIBRO / "structure" / "preamble.tex").read_text(encoding="utf-8")
    m = re.search(r"\\lstdefinestyle\{beautifulStyle\}\{(.*?)\n\}", texto, re.S)
    assert m, "el preámbulo no trae el estilo beautifulStyle"
    return "\n".join(sin_comentarios(l) for l in m.group(1).splitlines())


def test_una_linea_de_codigo_partida_se_marca():
    # Con breaklines, una línea larga sigue en la siguiente sin aviso: en Python, donde la
    # sangría es sintaxis, parece otra línea mal sangrada. postbreak la marca con una flecha.
    estilo = _estilo_del_codigo()
    assert re.search(r"breaklines\s*=\s*true", estilo)
    m = re.search(r"postbreak\s*=\s*(.+)", estilo)
    assert m, "breaklines sin postbreak: la continuación no se distingue"
    assert "hookrightarrow" in m.group(1)


def test_un_listado_no_deja_su_titulo_solo_al_pie_de_la_pagina():
    # Un listado se parte entre páginas donde caiga: sin pedir lugar antes, el título quedaba en una
    # página y todo su código en la otra. Vale para los de archivo y para los escritos en el capítulo.
    texto = "\n".join(l for _, l in lineas_de_codigo_tex(LIBRO / "structure" / "preamble.tex"))
    pide = re.search(r"\\newcommand\{\\lugarparalistado\}\{\\if@nobreak\\else\\Needspace\{(\d+)\\baselineskip\}\\fi\}", texto)
    assert pide and int(pide.group(1)) >= 6
    assert re.search(r"\\pretocmd\{\\lstinputlisting\}\{\\lugarparalistado\}", texto)
    assert re.search(r"\\BeforeBeginEnvironment\{lstlisting\}\{\\lugarparalistado\}", texto)


# Una línea en blanco dentro del docstring (tras «Nota.»), una entre métodos y dos entre clases.
CODIGO_CON_CORTES = """\
class A:
    x1 = 1
    x2 = 2
    x3 = 3
    x4 = 4
    x5 = 5
    x6 = 6
    x7 = 7
    x8 = 8

    def f(self):
        \"\"\"Nota.

        Más.
        \"\"\"
        return 1


class B:
    pass
"""


con_tex = pytest.mark.skipif(not shutil.which("pdflatex"), reason="sin TeX Live (la puerta lo exige)")


def _log_de_compilar(carpeta, cuerpo):
    """Lo que TeX escribe en el .log al compilar `cuerpo` con el preámbulo del libro."""
    (carpeta / "prueba.tex").write_text(
        r"\documentclass[12pt,a4paper]{book}\input{structure/preamble}\begin{document}" + cuerpo + r"\end{document}",
        encoding="utf-8")
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "prueba.tex"], cwd=carpeta, capture_output=True, timeout=120,
                   env={**os.environ, "TEXINPUTS": f"{LIBRO}:"})
    return (carpeta / "prueba.log").read_text(encoding="latin-1")


@con_tex
def test_un_listado_se_parte_en_las_lineas_en_blanco_y_no_entre_dos_seguidas(tmp_path):
    # listings deja cortar en cualquier línea: de 14 listados partidos, 11 quedaban a mitad de una
    # función. \showlists escribe en el .log la penalización que TeX ve antes de cada línea.
    (tmp_path / "ejemplo.py").write_text(CODIGO_CON_CORTES, encoding="utf-8")
    log = _log_de_compilar(tmp_path, r"\showboxdepth=0 \showboxbreadth=1000 Hola.\par"
                           r"\lstinputlisting[language=Python,caption=T]{ejemplo.py}\showlists")
    pagina = log[log.index("### current page:"):log.index("### recent contributions:")]
    titulo = pagina.index("\\vbox(")
    # Entre el título y la primera línea no hay dónde cortar.
    assert re.match(r"\\vbox[^\n]*\n\\penalty 10000\n", pagina[titulo:])
    # Cada línea del listado es una caja; antes de ella, su penalización.
    cortes = [int(p) for p in re.findall(r"\\penalty (-?\d+)\n(?:\\glue[^\n]*\n)+\\hbox", pagina[titulo:])]
    codigo = CODIGO_CON_CORTES.splitlines()
    assert len(cortes) == len(codigo)
    # Ni antes de una línea en blanco ni en las primeras ocho, que no quedan solas al pie.
    assert {c for linea, c in zip(codigo, cortes) if not linea.strip()} == {10000}
    assert set(cortes[:8]) == {10000}
    antes_de = {linea.strip(): corte for linea, corte in zip(codigo, cortes) if linea.strip()}
    assert antes_de["class B:"] < antes_de["def f(self):"] < antes_de["Más."] < 10000
    assert antes_de["Más."] == antes_de["return 1"] == antes_de["pass"]
    # Sin bastante estiramiento, TeX prefiere llenar la página a cortar donde se le pide.
    estira = re.search(r"\\glue\(\\topskip\) [\d.]+ plus ([\d.]+)", pagina)
    assert estira and float(estira.group(1)) >= 60
    preambulo = [l for _, l in lineas_de_codigo_tex(LIBRO / "structure" / "preamble.tex")]
    assert r"\raggedbottom" in preambulo  # ese estiramiento no se ve: la página queda corta


# Con babel en español, << y >> son abreviaturas de las comillas « »: dentro de
# \texttt salen como comillas y en el texto rompen la compilación (Loop 23:
# «\begin{document} ended by \end{quoting}»). Un {} en medio no alcanza, y el
# atajo también corre en las opciones de un listado y en matemáticas.
_DOBLES_ANGULOS = re.compile(r"<\s*(?:\{\})?\s*<|>\s*(?:\{\})?\s*>")
# Lo que se escribe tal cual: ahí >> no es atajo de babel.
_TAL_CUAL = re.compile(
    r"\\(?:verb|lstinline)\*?([^\w\s{]).*?\1|\\(?:path|url)\{[^}]*\}"
)
_OPCIONES = re.compile(r"\[[^\]]*\]")


def _texto_revisable(ruta):
    """(línea, texto) fuera de lo literal, con las opciones de cada listado."""
    crudas = ruta.read_text(encoding="utf-8").splitlines()
    for numero, linea in lineas_de_codigo_tex(ruta):
        abre = re.search(r"\\begin\{(?:" + "|".join(LITERALES) + r")\}$", linea)
        if abre:
            cruda = sin_comentarios(crudas[numero - 1])
            resto = cruda[cruda.index(abre.group(0)) + len(abre.group(0)) :]
            opciones = _OPCIONES.match(resto)
            linea += opciones.group(0) if opciones else ""
        yield numero, _TAL_CUAL.sub("", linea)


def dobles_angulos(lineas):
    """Líneas con << o >>, también partidos entre una línea y la siguiente."""
    malas = []
    anterior = None
    for numero, texto in lineas:
        if _DOBLES_ANGULOS.search(texto):
            malas.append((numero, texto.strip()))
        elif anterior is not None and _DOBLES_ANGULOS.search(
            anterior[1].rstrip()[-1:] + texto.lstrip()[:1]
        ):
            malas.append((anterior[0], anterior[1].strip() + " / " + texto.strip()))
        if texto.strip():
            anterior = (numero, texto)
    return malas


@pytest.mark.parametrize("ruta", TEX, ids=lambda r: r.name)
def test_sin_dobles_angulos_fuera_de_los_listados(ruta):
    malas = [f"{ruta.name}:{n}: {t}" for n, t in dobles_angulos(_texto_revisable(ruta))]
    assert not malas, (
        "<< o >> fuera de un listado: babel los vuelve comillas « ». En el texto "
        "usa \\textgreater{}\\textgreater{} (o \\textless), en matemáticas \\gg o "
        "\\ll, para código \\lstinline|a >> b|, o escribe « » directo:\n"
        + "\n".join(malas)
    )


@pytest.mark.parametrize(
    "lineas, mala",
    [
        ([r"(\texttt{mascara >> i \& 1})"], True),
        ([r"\texttt{x << 2}"], True),
        ([r"\texttt{x >{}> 2}"], True),
        ([r"$x >> y$"], True),
        ([r"\texttt{a >", r"> b}"], True),
        ([r"\texttt{mascara \textgreater{}\textgreater{} i}"], False),
        ([r"si $a > b$ y $b > c$"], False),
        ([r"«entre comillas»"], False),
        ([r"\verb|a >> b| y \lstinline|x << 1|"], False),
        ([r"\path{a>>b}"], False),
        ([r"si $a >", r"b$"], False),
    ],
)
def test_la_guarda_de_dobles_angulos(lineas, mala):
    numeradas = [(n, _TAL_CUAL.sub("", t)) for n, t in enumerate(lineas, 1)]
    assert bool(dobles_angulos(numeradas)) == mala


def test_la_guarda_lee_las_opciones_de_un_listado(tmp_path):
    ruta = tmp_path / "c.tex"
    ruta.write_text(
        "\\begin{lstlisting}[caption={a >> b}]\nx >> 1\n\\end{lstlisting}\n",
        encoding="utf-8",
    )
    assert [n for n, _ in dobles_angulos(_texto_revisable(ruta))] == [1]


# ------------------------------------------------------- índice de listados

MAIN = LIBRO / "main.tex"


def _listados_con_titulo():
    """Listados del libro que llevan caption (y entran al índice de listados)."""
    # Se lee el texto crudo: lineas_de_codigo_tex corta las opciones de un
    # \begin{lstlisting}[...], y ahí va el caption de los listados en línea.
    total = 0
    for ruta in TEX:
        for linea in map(sin_comentarios, ruta.read_text(encoding="utf-8").splitlines()):
            m = re.search(r"\\(?:lstinputlisting|begin\{lstlisting\})\s*\[([^\]]*)\]", linea)
            if m and re.search(r"(?<!\w)caption\s*=", m.group(1)):
                total += 1
    return total


def test_el_libro_trae_un_indice_de_listados():
    # Cada listado lleva número y título («Listado 2.1»); el índice los hace hallables.
    pedido = [l for _, l in lineas_de_codigo_tex(MAIN) if "\\lstlistoflistings" in l]
    assert pedido, "falta \\lstlistoflistings en main.tex"
    def contar(patron):
        return sum(len(re.findall(patron, r.read_text(encoding="utf-8"))) for r in TEX)

    en_linea = contar(r"\\begin\{lstlisting\}\s*\[[^\]]*caption")
    de_archivo = contar(r"\\lstinputlisting\s*\[[^\]]*caption")
    assert en_linea >= 1 and de_archivo >= 1
    assert _listados_con_titulo() == en_linea + de_archivo


def test_el_indice_de_listados_se_titula_en_espanol():
    # Sin esto, listings lo titula «Listings».
    texto = PREAMBULO.read_text(encoding="utf-8")
    assert re.search(r"\\renewcommand\{\\lstlistlistingname\}\{Índice de listados\}", texto)


def test_el_numero_de_un_listado_de_dos_cifras_cabe_en_el_indice():
    # «2.10.» con los 2,3em de listings toca el título (Loop 30, visto en el PDF).
    m = re.search(
        r"\\renewcommand\*?\{\\l@lstlisting\}\{\\@dottedtocline\{1\}\{[\d.]+em\}\{([\d.]+)em\}\}",
        PREAMBULO.read_text(encoding="utf-8"),
    )
    assert m and float(m.group(1)) >= 2.8


@con_tex
def test_un_titulo_largo_no_llega_a_su_numero_de_pagina_en_el_indice(tmp_path):
    # Los puntos del medio podían medir 0: un título que justo cabía tocaba el número («repetidos 49»).
    # Si sobran 0,5em antes del número, el título tiene que pasar a dos líneas; si sobran 3em, no.
    medir = r"""\makeatletter\newcommand{\titulo}{Para qué sirve: costo de las operaciones en estructuras lineales de Python}%
      \newcommand{\alto}[2]{\setbox0\hbox{\titulo}\dimen0=\wd0
      \advance\dimen0 1.5em \advance\dimen0 \@pnumwidth \advance\dimen0 #2
      \setbox0\vbox{\hsize=\dimen0 \@dottedtocline{1}{1.5em}{2.8em}{\titulo}{49}}%
      \typeout{#1: \the\ht0}}\alto{justo}{0.5em}\alto{holgado}{3em}\makeatother"""
    log = _log_de_compilar(tmp_path, medir)
    assert not re.findall(r"^(?:Over|Under)full.*", log, re.M)
    alto = {n: float(a) for n, a in re.findall(r"^(justo|holgado): ([\d.]+)pt", log, re.M)}
    assert alto["justo"] > alto["holgado"] + 10


@con_tex
def test_los_listados_resaltan_las_palabras_de_python_3(tmp_path):
    # listings trae las de Python 2: None, with y yield salían como un nombre cualquiera
    integradas = {n for n in vars(builtins) if n[0].islower()}
    del_sitio = {"copyright", "credits", "exit", "license", "quit"}  # las pone el módulo site, para la consola
    opcionales = {"aiter", "anext"}  # de Python 3.10, el libro no las usa
    resaltadas = set(keyword.kwlist) | integradas - del_sitio - opcionales
    de_python_2 = set("access apply basestring buffer cmp coerce execfile file intern long reduce reload "
                      "unichr unicode xrange".split())
    palabras = sorted(resaltadas | de_python_2 | {"total"})
    colores = _colores(tmp_path, "\n".join(palabras))
    assert set().union(*colores.values()) == set(palabras)
    assert colores["codeKeyword"] == resaltadas


@con_tex
def test_los_listados_distinguen_comentarios_docstrings_y_cadenas(tmp_path):
    codigo = [
        "'''uno \"dos\"'''",
        "Tres = 'cuatro' + \"cinco's\"  # seis 'siete'",
        r"Once = 'doce\' trece' + f'catorce'",
        '"""ocho "nueve" diez"""',
        "With",
    ]
    assert _colores(tmp_path, "\n".join(codigo)) == {
        "codeComment": {"uno", "dos", "seis", "siete", "ocho", "nueve", "diez"},
        "codeString": {"cuatro", "cinco", "s", "doce", "trece", "catorce"},
        "secondaryColor": {"Tres", "Once", "f", "With"},
    }


@con_tex
@pytest.mark.parametrize("lenguaje, codigo", [
    ("Python", "nota = 'sí'  # y no 'no'\ncurso = \"2B\"\n"),
    ("JavaScript", "const nota = 'sí'; // y no 'no'\nconst curso = `2${letra}`;\n"),
])
def test_un_listado_se_copia_como_se_escribio(tmp_path, lenguaje, codigo):
    (tmp_path / "ejemplo.txt").write_text(codigo, encoding="utf-8")
    log = _log_de_compilar(tmp_path, rf"\setbox0\vbox{{\lstinputlisting[language={lenguaje}]{{ejemplo.txt}}}}"
                           r"\showboxbreadth=10000 \showboxdepth=20 \showbox0")
    se_copia, visto, oculto = "", "", False
    for renglon in log[log.index("> \\box0="):].splitlines():
        if "ActualText()" in renglon:
            oculto = True  # se ve, y al copiar no va: el número de la línea y la flecha de una partida
        elif "{EMC}" in renglon:
            oculto = False
        elif letra := re.search(r"\\(\w+)/\w+/\S+ (\S+)$", renglon):
            visto += letra[2]
            if not oculto:
                # en T1 esas dos son comillas curvas; las rectas están en TS1
                assert letra[2] not in "'`" or letra[1] == "TS1", renglon
                se_copia += letra[2]
    assert "1" in visto and "1" not in se_copia
    assert se_copia.replace("^^ed", "í") == "".join(codigo.split())


def _colores(carpeta, codigo):
    """Las palabras de `codigo` según el color con que salen en un listado de Python."""
    (carpeta / "ejemplo.py").write_text(codigo, encoding="utf-8")
    log = _log_de_compilar(carpeta, r"\setbox0\vbox{\lstinputlisting[language=Python,numbers=none,columns=fullflexible]{ejemplo.py}}"
                           r"\showboxbreadth=10000 \showboxdepth=20 \showbox0")
    preambulo = (LIBRO / "structure" / "preamble.tex").read_text(encoding="utf-8")
    nombres = {tuple(round(int(n) / 255, 3) for n in rgb.split(",")): nombre
               for nombre, rgb in re.findall(r"\\definecolor\{(\w+)\}\{RGB\}\{([\d, ]+)\}", preambulo)}
    pila, colores, palabra = [], {}, ""
    # el .log trae un renglón por letra («\T1/fvm/b/n/10 y»); el color se apila antes y se saca después
    for renglon in log[log.index("> \\box0="):].splitlines():
        if letra := re.search(r"\\T1/fvm/\S+ (\w)$", renglon):
            palabra += letra[1]
            continue
        if palabra:
            colores.setdefault(pila[-1], set()).add(palabra)
            palabra = ""
        if color := re.search(r"\\pdfcolorstack 0 push \{([\d.]+) ([\d.]+) ([\d.]+) rg", renglon):
            pila.append(nombres.get(tuple(round(float(n), 3) for n in color.groups())))
        elif "\\pdfcolorstack 0 push" in renglon:
            pila.append(None)
        elif "\\pdfcolorstack 0 pop" in renglon:
            pila.pop()
    return colores


def test_la_tabla_de_expresiones_cortas_dice_lo_que_dan():
    tabla = re.search(r"\\label\{tab:atajos\}.*?\\end\{table\}", (LIBRO / "chapters" / "python.tex").read_text("utf-8"), re.S)[0]

    def codigo(celda):
        texto = re.fullmatch(r"\\texttt\{(.*)\}", celda.strip())[1]
        for orden, signo in ((r"\textquotedbl{}", '"'), (r"\textless{}", "<"), (r"\symbol{37}", "%"), (r"\textbar{}", "|"), (r"\textgreater{}", ">")):
            texto = texto.replace(orden, signo)
        return re.sub(r"\\([{}%_])", r"\1", texto)

    filas = [fila.split(" & ") for fila in tabla.splitlines() if r"\texttt" in fila]
    assert len(filas) == 16
    for expresion, valor, _ in filas:
        assert repr(eval(codigo(expresion))) == repr(eval(codigo(valor))), expresion


def test_lo_que_el_texto_dice_de_las_escrituras_cortas():
    texto = " ".join((LIBRO / "chapters" / "python.tex").read_text("utf-8").split())
    assert rf"\texttt{{-7 // 2}} da \texttt{{{-7 // 2}}}" in texto
    propia = de_otro = [1]
    propia += [9]  # la misma lista: el otro nombre lo ve
    assert de_otro == [1, 9]
    propia = propia + [9]
    assert de_otro == [1, 9]
    a, b = 1, 2
    a, b = b, a
    assert (a, b) == (2, 1)


# Las escrituras que `_escrituras` reconoce en los listados, y cómo aparece cada una donde el capítulo de Python la
# explica. Si un ejemplo nuevo usa otra de las que reconoce, la prueba falla: se explica en el texto y se anota aquí. Mira
# la forma y no los tipos: `del d[k]` de un dict cuenta como el de una lista, y `a & b` de dos set, como el de los bits. Y
# comprueba que el ejemplo o la frase esté en el texto; si explica bien, lo juzga quien lee.
EXPLICADAS = {
    "a // b": "17 // 5", "a % b": "17 % 5", "a ** b": "2 ** 10", "a < b < c": "1 <= 5 < 5",
    "a[:j]": "[5, 6, 7, 8][:2]", "a[i:]": "[5, 6, 7, 8][2:]", "a[-1]": "[5, 6, 7, 8][-1]", "[a] * n": "[0] * 3",
    "a[::-1]": "[5, 6, 7, 8][::-1]", "[*a]": "[1, *[2, 3], 4]", "a in b": "6 in [5, 6, 7]", "a not in b": "al revés, not in",
    "a is b": "se escribe x is None", "a is not b": "o x is not None", "(a,)": "(7,)",
    "x if c else y": '"sí" if 3 > 2 else "no"', 'f"…"': 'f"van {2 + 1}"', "!r": "el !r pide el valor",
    "{… for …}": "{x * x for x in", "{k: v for …}": "{x: x * x for x in", "[… for …]": "[funcion(x) for x in valores] arma",
    "f(… for …)": "es una comprensión entre paréntesis", "a += b": "suma += x", "a -= b": "También hay -=,",
    "a *= b": "-=, *= y", "a //= b": "y //=, y", "a |= b": "y |= para agregarle a un set",
    "a, b = …": "a, b = b, a calcula", "a = b = …": "con i = j = 0", "return a, b": "return izq, der devuelve",
    "for a, b in …": "for i, x in enumerate(datos): recorre", ":=": "while lote := siguiente(): asigna",
    "del": "del datos[i] saca", "break": "break termina", "continue": "continue pasa", "lambda": "existe lambda, sin nombre",
    "nonlocal": "Con nonlocal se avisa", "yield": "Una función que tiene un yield en su cuerpo es un generador", "yield from": "entrega otro generador está yield from",
    "try": "va en try, y qué hacer si falla", "finally": "finally: corre siempre", "raise … from": "Con from error queda dicho",
    "with": "with se encarga", "@": "La línea que empieza con @ es un decorador", "assert": "una función con un assert",
    "f(a, *, b)": "Los que van después de un * solo", "f(*a) en el def": "Un * pegado a un parámetro",
}
# Estas dos se explican donde se usan, en el capítulo de algoritmos.
EXPLICADAS_ALGORITMOS = {"a >> b": "mascara >> i corre los bits", "a & b": "& 1 deja solo el último"}

_SIGNOS = {ast.FloorDiv: "//", ast.Mod: "%", ast.Pow: "**", ast.RShift: ">>", ast.LShift: "<<", ast.BitAnd: "&",
           ast.BitOr: "|", ast.BitXor: "^", ast.MatMult: "@", ast.Div: "/",
           ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}
# Las que se reconocen por su nodo, sin mirar más.
_SIMPLES = {
    ast.IfExp: "x if c else y", ast.JoinedStr: 'f"…"', ast.SetComp: "{… for …}", ast.DictComp: "{k: v for …}",
    ast.ListComp: "[… for …]", ast.GeneratorExp: "f(… for …)", ast.NamedExpr: ":=", ast.Break: "break",
    ast.Continue: "continue", ast.Lambda: "lambda", ast.Nonlocal: "nonlocal", ast.Global: "global", ast.Yield: "yield",
    ast.YieldFrom: "yield from", ast.Try: "try", ast.With: "with", ast.Assert: "assert", ast.Match: "match",
    ast.AsyncFunctionDef: "async", ast.Await: "await", ast.TryStar: "except*", ast.AnnAssign: "x: tipo", ast.Invert: "~a",
    ast.TypeAlias: "type", ast.AsyncFor: "async for", ast.AsyncWith: "async with",
}


def _escrituras(arbol):
    def hay(nodos, tipo):
        return any(isinstance(x, tipo) for x in nodos)

    for n in ast.walk(arbol):
        if type(n) in _SIMPLES:
            yield _SIMPLES[type(n)]
        match n:
            case ast.BinOp(left=ast.Constant(value=str()), op=ast.Mod()):
                yield "texto % a"
            case ast.BinOp(op=op) if not isinstance(op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
                yield f"a {_SIGNOS[type(op)]} b"
            case ast.AugAssign(op=op):
                yield f"a {_SIGNOS[type(op)]}= b"
            case ast.Compare(ops=ops):
                if len(ops) > 1:
                    yield "a < b < c"
                for tipo, nombre in ((ast.In, "a in b"), (ast.NotIn, "a not in b"), (ast.Is, "a is b"), (ast.IsNot, "a is not b")):
                    if hay(ops, tipo):
                        yield nombre
            case ast.Subscript(slice=ast.Slice(lower=desde, upper=hasta, step=paso), ctx=uso):
                if isinstance(uso, ast.Store):
                    yield "a[i:j] = …"
                elif paso is None:
                    yield f"a[{'i' if desde else ''}:{'j' if hasta else ''}]"
                else:
                    yield "a[::-1]" if (desde, hasta, ast.unparse(paso)) == (None, None, "-1") else "a[i:j:k]"
            case ast.Subscript(slice=ast.UnaryOp(op=ast.USub())):
                yield "a[-1]"
            case ast.BinOp(left=ast.List(), op=ast.Mult()):
                yield "[a] * n"
            case ast.List(elts=elts, ctx=uso) | ast.Tuple(elts=elts, ctx=uso) if hay(elts, ast.Starred):
                yield "a, *b = …" if isinstance(uso, ast.Store) else "[*a]"
            case ast.List(ctx=ast.Store()):
                yield "[a, b] = …"
            case ast.Tuple(elts=[_]):
                yield "(a,)"
            case ast.Set(elts=elts) if hay(elts, ast.Starred):
                yield "[*a]"
            case ast.Delete(targets=destinos):
                for destino in destinos:
                    yield "del" if isinstance(destino, ast.Subscript) else "del a"
            case ast.Dict(keys=claves) if None in claves:
                yield "{**a}"
            case ast.Call(args=args, keywords=con_nombre):
                if hay(args, ast.Starred):
                    yield "f(*a)"
                if any(k.arg is None for k in con_nombre):
                    yield "f(**a)"
            case ast.JoinedStr(values=partes):
                for antes, parte in zip(partes, partes[1:]):  # f"{a=}" llega como el texto «a=» y el valor de a
                    if isinstance(antes, ast.Constant) and isinstance(parte, ast.FormattedValue) \
                            and antes.value.endswith(ast.unparse(parte.value) + "="):
                        yield "{a=}"
            case ast.FormattedValue(conversion=conversion, format_spec=formato):
                if conversion != -1:
                    yield f"!{chr(conversion)}"
                if formato:
                    yield 'f"{a:.2f}"'
            case ast.Assign(targets=destinos):
                if len(destinos) > 1:
                    yield "a = b = …"
                if hay(destinos, ast.Tuple):
                    yield "a, b = …"
            case ast.Return(value=ast.Tuple()):
                yield "return a, b"
            case ast.For(target=ast.Tuple()) | ast.comprehension(target=ast.Tuple()):
                yield "for a, b in …"
            case ast.Raise(cause=causa) if causa:
                yield "raise … from None" if ast.unparse(causa) == "None" else "raise … from"
            case ast.Try(finalbody=final) if final:
                yield "finally"
            case ast.arguments():
                for hay_uno, nombre in ((n.kwonlyargs, "f(a, *, b)"), (n.vararg, "f(*a) en el def"), (n.posonlyargs, "f(a, /)"),
                                        (n.kwarg, "f(**a) en el def")):
                    if hay_uno:
                        yield nombre
        if isinstance(n, (ast.For, ast.While)) and n.orelse:
            yield "for … else"
        if getattr(n, "decorator_list", None):
            yield "@"
        if getattr(n, "annotation", None) or getattr(n, "returns", None):
            yield "x: tipo"


@pytest.mark.parametrize("codigo, escritura", [
    ("a[::2]", "a[i:j:k]"), ("a[1:3] = []", "a[i:j] = …"), ("a, *b = c", "a, *b = …"), ("f(**a)", "f(**a)"), ("{**a}", "{**a}"),
    ("a %= 2", "a %= b"), ("a /= 2", "a /= b"), ('f"{a:.2f}"', 'f"{a:.2f}"'), ("~a", "~a"), ("def f(a, /): 0", "f(a, /)"),
    ("def f(**k): 0", "f(**a) en el def"), ("def f(a: int): 0", "x: tipo"), ("def f() -> int: 0", "x: tipo"),
    ("for x in a: 0\nelse: 1", "for … else"), ("a << 1", "a << b"), ("a | b", "a | b"), ("a[::-1]", "a[::-1]"),
    ("(1,)", "(a,)"), ("[a, b] = c", "[a, b] = …"), ("del a", "del a"), ("'%s' % a", "texto % a"), ("a not in b", "a not in b"),
    ("a is not b", "a is not b"), ("a -= 1", "a -= b"),
    ('f"{a=}"', "{a=}"), ('f"{a!s}"', "!s"), ("raise a from None", "raise … from None"), ("del a[0], b", "del a"),
])
def test_reconoce_una_escritura_nueva(codigo, escritura):
    assert escritura in set(_escrituras(ast.parse(codigo)))


def _listados_de_python(fuente):
    """El código de cada listado de Python: el nombre de su archivo o su título, y el texto."""
    archivos = re.findall(r"\\lstinputlisting.*?\{([^{}\s]+\.py)\}", fuente, re.S)
    escritos = [(opciones, codigo) for opciones, codigo
                in re.findall(r"\\begin\{lstlisting\}\s*\[(.*?)\][ \t]*\n(.*?)\\end\{lstlisting\}", fuente, re.S)
                if re.search(r"(?i)language\s*=\s*python\b", opciones)]
    leidos, anunciados = len(archivos) + len(escritos), len(re.findall(r"(?i)language\s*=\s*python\b", fuente))
    assert leidos == anunciados, f"hay {anunciados} listados de Python y se pudieron leer {leidos}"
    return {r: (LIBRO / r).read_text("utf-8") for r in archivos} | dict(escritos)


@pytest.mark.parametrize("listado", [
    "\\begin{lstlisting}[%s]\nglobal x\n\\end{lstlisting}" % opciones for opciones in (
        "language=Python", "language=Python, caption={Uno [1]}", "caption=X, language=Python", "language=Python,\n  label=z")
] + ["  \\lstinputlisting[language=Python,\n  caption=X]\n  {code/python/reinas.py}"])
def test_lee_el_listado_como_sea_que_este_escrito(listado):
    assert len(_listados_de_python(listado)) == 1


def test_un_listado_que_no_se_puede_leer_se_avisa():
    with pytest.raises(AssertionError, match="hay 1 listados de Python y se pudieron leer 0"):
        _listados_de_python("\\begin{lstlisting}[language=Python] x = 1\n\\end{lstlisting}")


def _solo_el_texto(texto):
    """El .tex como se lee: sin listados, títulos ni partes apagadas, y sin las órdenes que solo cambian la letra."""
    texto = re.sub(r"\\begin\{lstlisting\}.*?\\end\{lstlisting\}|\\lstinputlisting.*?\{[^{}\s]+\.\w+\}|\\iffalse\b.*?\\fi\b", "",
                   texto, flags=re.S)
    texto = "\n".join(sin_comentarios(linea) for linea in texto.splitlines())  # lo comentado no se lee
    texto = texto.replace(r"\{", "\0").replace(r"\}", "\1")
    llaves = r"\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}"
    texto = re.sub(r"\\(?:chapter|(?:sub)*section|(?:sub)?paragraph|caption)\*?(?:\[[^\]]*\])?" + llaves, "", texto)
    for orden, signo in (("textquotedbl", '"'), ("textless", "<"), ("textgreater", ">"), ("textbar", "|"), ("symbol{37}", "%")):
        texto = texto.replace(f"\\{orden}{{}}", signo).replace(f"\\{orden}", signo)
    texto = re.sub(r"\\(?:texttt|textbf|emph|mbox)(?=\{)|[{}]", "", texto)
    return " ".join(re.sub(r"\\([%_&#$])", r"\1", texto).replace("\0", "{").replace("\1", "}").split())


@pytest.mark.parametrize("escondido", [
    "% Aquí hola", "\\section{Con \\texttt{hola}}", "\\caption[c]{hola}", "\\iffalse\nhola\n\\fi",
    "\\begin{lstlisting}[language=Python]\nhola\n\\end{lstlisting}", "\\lstinputlisting[caption={hola}]{code/python/a.py}",
])
def test_solo_cuenta_lo_que_esta_en_el_texto(escondido):
    assert _solo_el_texto(f"antes\n{escondido}\ndespués") == "antes después"


def test_toda_escritura_de_los_listados_esta_explicada():
    capitulos = {p.stem: p for p in sorted((LIBRO / "chapters").glob("*.tex"))}
    fuente = "\n".join(p.read_text("utf-8") for p in capitulos.values())
    usadas = {e: donde for donde, codigo in _listados_de_python(fuente).items() for e in _escrituras(ast.parse(codigo))}
    todas = EXPLICADAS | EXPLICADAS_ALGORITMOS
    assert {e: r for e, r in usadas.items() if e not in todas} == {}, "explícala en el libro y anótala en EXPLICADAS"
    assert set(todas) - set(usadas) == set(), "ya no la usa ningún listado: sácala de EXPLICADAS"
    for marcas, capitulo in ((EXPLICADAS, "python"), (EXPLICADAS_ALGORITMOS, "algoritmos")):
        texto = _solo_el_texto(capitulos[capitulo].read_text("utf-8"))
        assert {e: marca for e, marca in marcas.items() if marca not in texto} == {}, f"falta en {capitulo}.tex"
