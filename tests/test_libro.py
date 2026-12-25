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
import sys
import unicodedata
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


con_tex = pytest.mark.skipif(not shutil.which("pdflatex"), reason="sin TeX Live (la puerta lo exige)")


def _log_de_compilar(carpeta, cuerpo):
    """Lo que TeX escribe en el .log al compilar `cuerpo` con el preámbulo del libro."""
    (carpeta / "prueba.tex").write_text(
        r"\documentclass[12pt,a4paper,openany]{book}\input{structure/preamble}\begin{document}" + cuerpo + r"\end{document}",
        encoding="utf-8")
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "prueba.tex"], cwd=carpeta, capture_output=True, timeout=120,
                   env={**os.environ, "TEXINPUTS": f"{LIBRO}:"})
    return (carpeta / "prueba.log").read_text(encoding="latin-1")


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


@con_tex
def test_los_marcadores_llevan_a_cada_indice_y_dicen_lo_que_dice_el_titulo(tmp_path):
    # Los cuatro índices del comienzo no estaban en el panel de marcadores, y ahí «n log n» salía «n logn».
    pedidos = [l.strip() for _, l in lineas_de_codigo_tex(LIBRO / "main.tex")
               if re.match(r"\\(tableofcontents|(lst)?listof\w+)", l)]
    titulos = [l for r in TEX for _, l in lineas_de_codigo_tex(r) if re.match(r"\\(chapter|(sub)*section)\{", l)]
    assert len(pedidos) == 4 and len(titulos) > 100
    log = _log_de_compilar(tmp_path, "\\pdfcompresslevel=0 \\pdfobjcompresslevel=0 Portada.\n" + "\n".join(pedidos + titulos))
    assert "Token not allowed in a PDF string" not in log, "usa \\texorpdfstring{fórmula}{texto}"
    marcadores = [
        re.sub(rb"\\(\d{3}|.)", lambda m: bytes([int(m[1], 8)]) if len(m[1]) == 3 else m[1], bytes.fromhex(crudo)).decode("utf-16")
        for crudo in re.findall(r"\\BKM@entry\{id=.*\}\{(\w+)\}", (tmp_path / "prueba.aux").read_text("latin-1"))]
    assert marcadores[:4] == ["Índice general", "Índice de figuras", "Índice de tablas", "Índice de listados"]
    assert len(marcadores) == 4 + len(titulos)
    assert any(m.endswith("¿Se puede más rápido que n log n?") for m in marcadores)
    # A qué página lleva cada uno: tras la portada, un índice por página
    pdf = (tmp_path / "prueba.pdf").read_bytes().decode("latin-1")
    partes = re.split(r"^(?:% )?(\d+) 0 obj$", pdf, flags=re.M)  # con «% », los que van dentro de otro
    objetos = dict(zip(partes[1::2], partes[2::2]))
    paginas = [n for n, o in objetos.items() if o.startswith("\n<<\n/Type /Page\n")]
    destinos = dict(re.findall(r"\((indice-[^)]*)\) (\d+) 0 R", pdf))
    en = {nombre: paginas.index(re.search(r"/D \[(\d+) 0 R", objetos[n])[1]) for nombre, n in destinos.items()}
    assert [en[nombre] for nombre in sorted(en)] == [1, 2, 3, 4]


@con_tex
def test_en_los_indices_el_numero_no_queda_pegado_a_su_titulo(tmp_path):
    # Con los anchos de fábrica, «3.10.» y «2.11.» quedaban a 3,6pt del título, y «3.10.10.» no cabía. Aquí
    # se mide cada uno; reemplaza a la prueba que solo leía el ancho escrito para los listados (Loop 30).
    entradas = {"section": "3.10", "subsection": "3.10.10", "figure": "2.10", "table": "2.10", "lstlisting": "2.10"}
    log = _log_de_compilar(tmp_path, r"\makeatletter\renewcommand{\numberline}[1]{\setbox0\hbox{#1.}\typeout{SOBRA "
                           r"\the\dimexpr\@tempdima-\wd0}}" + "".join(
                               rf"\csname l@{tipo}\endcsname{{\numberline{{{n}}}T}}{{1}}" for tipo, n in entradas.items()))
    sobra = [float(x) for x in re.findall(r"SOBRA (-?[\d.]+)pt", log)]
    assert len(sobra) == len(entradas) and min(sobra) >= 5, dict(zip(entradas, sobra))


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


def test_un_signo_de_mayor_o_menor_no_se_come_el_espacio():
    # También es un atajo de babel cuando va solo: «x > 0» sale «x >0». Fuera de una fórmula va \\textgreater{}.
    formula = re.compile(r"\$[^$]*\$|\\\[.*?\\\]|\\begin\{((?:align|equation|gather)\*?)\}.*?\\end\{\1\}", re.S)
    malas = []
    for ruta in TEX:
        numeros, lineas = zip(*_texto_revisable(ruta))
        fuera = formula.sub(lambda m: "\n" * m[0].count("\n"), "\n".join(lineas)).split("\n")
        malas += [f"{ruta.name}:{numero}: {linea.strip()}" for numero, linea in zip(numeros, fuera, strict=True)
                  if re.search(r"[<>]\s", linea.split(r"\begin{lstlisting}")[0] + "\n")]
    assert malas == [], "escribe \\textgreater{} o \\textless{}"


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


# ------------------------------------------------------- índice alfabético

def _entradas_del_indice():
    """Las entradas ``\\index`` de los capítulos: (clave, texto, a qué remite o None)."""
    todas = []
    for ruta in sorted((LIBRO / "chapters").glob("*.tex")):
        for clave, texto, remite in re.findall(
                r"\\index\{([^{}|@]*)@?((?:[^{}|]|\{[^{}]*\})*)(?:\|see\{([^{}]*)\})?\}", ruta.read_text("utf-8")):
            todas.append((clave, texto or clave, remite or None))
    return todas


def test_el_libro_trae_un_indice_alfabetico():
    assert "\\indicealfabetico" in [l.strip() for _, l in lineas_de_codigo_tex(MAIN)]
    preambulo = [l.strip() for _, l in lineas_de_codigo_tex(PREAMBULO)]
    assert "\\makeindex" in preambulo and any("\\printindex" in l for l in preambulo)
    entradas = _entradas_del_indice()
    crudas = sum(r.read_text("utf-8").count("\\index{") for r in (LIBRO / "chapters").glob("*.tex"))
    assert len(entradas) == crudas > 200
    # makeindex ordena por byte: con una tilde en la clave, «árbol» quedaría después de la z.
    for clave, texto, _ in entradas:
        sin_ordenes = re.sub(r"\\texttt\{([^{}]*)\}", r"\1", texto).replace("$", "").replace("\\_", "_")
        letras = unicodedata.normalize("NFD", sin_ordenes).lower()
        debe = "".join(l for l in letras if not unicodedata.combining(l))
        assert clave == debe, f"\\index{{{clave}}}: la clave de «{texto}» es {debe}@"


def test_cada_vease_del_indice_lleva_a_una_entrada_con_pagina():
    entradas = _entradas_del_indice()
    con_pagina = {texto for _, texto, remite in entradas if remite is None}
    assert [e for e in entradas if e[2] and e[2] not in con_pagina] == []
    remiten = [texto for _, texto, remite in entradas if remite]
    assert len(remiten) == len(set(remiten)), "un término remite dos veces"
    assert not set(remiten) & con_pagina, "un término tiene página y además remite a otro"


def test_un_termino_en_ingles_se_encuentra_en_el_indice():
    # «una pila (stack)»: quien leyó «stack» en otra parte lo busca así.
    entradas = {texto.lower() for _, texto, _ in _entradas_del_indice()}
    faltan = []
    for ruta in sorted((LIBRO / "chapters").glob("*.tex")):
        texto = re.sub(r"\\index\{(?:[^{}]|\{[^{}]*\})*\}", "", ruta.read_text("utf-8"))
        for ingles in re.findall(r"(?:\\textbf\{[^{}]*\}\s+|section\{[^{}]*)\(\\emph\{([^{}]*)\}", texto):
            termino = " ".join(ingles.split()).lower()
            if not {termino, termino.removesuffix("s")} & entradas:
                faltan.append(f"{ruta.name}: {ingles}")
    assert faltan == []


RESERVADAS_DE_JS = set("""async await catch class const else export extends finally for function if import in instanceof
    let new null return super this throw try typeof var while""".split())
IGUALES_QUE_EN_PYTHON = {"class", "else", "for", "if", "in", "return", "try", "while"}


@pytest.mark.parametrize("capitulo, palabras", [
    ("python.tex", set(keyword.kwlist) - {"True", "False", "not"} | {"list", "dict", "set", "enumerate", "range", "self"}),
    ("javascript.tex", RESERVADAS_DE_JS - IGUALES_QUE_EN_PYTHON),
])
def test_las_palabras_del_lenguaje_que_un_capitulo_presenta_estan_en_el_indice(capitulo, palabras):
    # Quien topa con un «nonlocal» no sabe que eso se llama «dónde vive cada nombre»: busca la palabra.
    texto = (LIBRO / "chapters" / capitulo).read_text("utf-8")
    en_el_indice = set(re.findall(r"\\index\{[^{}|@]*@\\texttt\{([^{}]*)\}\}", texto))
    sin_indice = re.sub(r"\\index\{(?:[^{}]|\{[^{}]*\})*\}", "", texto)
    presentadas = {p for p in palabras if f"\\texttt{{{p}}}" in sin_indice}
    assert len(presentadas) > 10
    assert presentadas - en_el_indice == set()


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
    opcionales = {"aiter", "anext", "frozendict", "sentinel"}  # de Python 3.10 y 3.15, el libro no las usa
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


def test_nadie_nombra_a_la_seccion_anterior_ni_a_la_siguiente():
    # «La sección anterior» deja de ser cierto apenas se agrega una en medio.
    for ruta in sorted((LIBRO / "chapters").glob("*.tex")):
        texto = " ".join(ruta.read_text("utf-8").split())
        assert re.findall(r"[^.]*\b(?:(?:sección|capítulo) (?:anterior|siguiente|previ[ao]|que sigue)|(?:anterior|siguiente) (?:sección|capítulo))\b", texto) == [], ruta.name


def test_la_tabla_de_expresiones_cortas_dice_lo_que_dan():
    tabla = re.search(r"\\label\{tab:atajos\}.*?\\end\{table\}", (LIBRO / "chapters" / "python.tex").read_text("utf-8"), re.S)[0]

    def codigo(celda):
        texto = re.fullmatch(r"\\texttt\{(.*?)\}(?:\\index\{.*\})?", celda.strip())[1]
        for orden, signo in ((r"\textquotedbl{}", '"'), (r"\textless{}", "<"), (r"\symbol{37}", "%"), (r"\textgreater{}", ">")):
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


def test_los_readme_nombran_los_paquetes_que_el_libro_usa():
    # makeidx y bookmark entraron al preámbulo y la lista del README siguió igual: nadie la comparaba
    preambulo = "".join(sin_comentarios(linea) + "\n" for archivo in (LIBRO / "main.tex", LIBRO / "structure/preamble.tex")
                        for linea in archivo.read_text("utf-8").splitlines())
    usa = {p.strip() for lista in re.findall(r"\\usepackage(?:\[[^]]*\])?\{([^}]*)\}", preambulo) for p in lista.split(",")}
    leeme = (LIBRO / "README.md").read_text("utf-8")
    parrafo = leeme[leeme.index("usa estos paquetes de LaTeX"):leeme.index("Desde esta carpeta")]
    assert set(re.findall(r"`([^`]+)`", parrafo)) == usa

    # y los de apt son los que instala `entorno --instalar`
    raiz = LIBRO.parent
    del_loop = re.search(r"PAQUETES_TEX = \(([^)]*)\)", (raiz / "loop/loop.py").read_text("utf-8"))[1]
    de_apt = set(re.findall(r'"([^"]+)"', del_loop))
    raices = re.search(r"apt-get install (.*?)\ncd ", (raiz / "README.md").read_text("utf-8"), re.S)[1]
    assert set(raices.replace("\\", " ").split()) == de_apt
    assert set(re.search(r"bastan los paquetes\s+`([^`]+)`", leeme)[1].split()) == de_apt


@con_tex
@pytest.mark.skipif(not shutil.which("latexmk"), reason="sin latexmk (la puerta lo exige)")
def test_latexmk_c_borra_lo_que_genero_y_deja_el_pdf(tmp_path):
    # Los README lo prometen, y quedaban main.lol y el .aux de cada capítulo
    (tmp_path / "chapters").mkdir()
    (tmp_path / "anexos").mkdir()
    (tmp_path / "anexos/dos.tex").write_text("\\chapter{Dos}\n")
    (tmp_path / "chapters/uno.tex").write_text("\\chapter{Uno}\n\\begin{lstlisting}[caption=T]\nx\n\\end{lstlisting}\n")
    (tmp_path / "main.tex").write_text(
        "\\documentclass{report}\n\\usepackage{listings}\n\\begin{document}\n"
        "\\tableofcontents\n\\lstlistoflistings\n\\include{chapters/uno}\n\\include{anexos/dos}\n\\end{document}\n")
    shutil.copy(LIBRO / ".latexmkrc", tmp_path)
    escritos = {".latexmkrc", "main.tex", "chapters/uno.tex", "anexos/dos.tex"}

    def archivos():
        return {str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*") if p.is_file()}

    subprocess.run(["latexmk", "-pdf", "-interaction=batchmode", "main.tex"], cwd=tmp_path, capture_output=True,
                   timeout=120, check=True)
    assert {"main.lol", "chapters/uno.aux"} <= archivos()
    subprocess.run(["latexmk", "-c"], cwd=tmp_path, capture_output=True, timeout=60, check=True)
    assert archivos() == escritos | {"main.pdf"}


MINIMA = (3, 10)  # por `int | None` en curso.py; con 3.9 no se puede ni importar


def test_se_dice_con_que_python_corren_los_ejemplos():
    pide = f"Python {MINIMA[0]}.{MINIMA[1]} o posterior"
    for ruta in (LIBRO.parent / "README.md", LIBRO / "README.md", LIBRO / "chapters" / "introduction.tex"):
        assert pide in " ".join(ruta.read_text("utf-8").split()), ruta
    for ruta in sorted(CODIGO.rglob("*.py")):  # nota parte de la sintaxis más nueva, no toda (book/README.md)
        ast.parse(ruta.read_text("utf-8"), feature_version=MINIMA)


def test_la_tabla_de_la_calculadora_va_en_el_orden_del_codigo(monkeypatch):
    monkeypatch.syspath_prepend(str(CODIGO / "python"))
    from calculadora import CUENTA, calcular, separar

    texto = (LIBRO / "chapters" / "algoritmos.tex").read_text("utf-8")
    cuenta = re.search(r"al calcular \\texttt\{([^}]*)\}", texto)[1]
    filas = [[" ".join(re.findall(r"\\texttt\{([^}]*)\}", celda)) for celda in fila.split("&")]
             for fila in texto[texto.index(r"\label{tab:calculadora}"):].split(r"\hline")[2].split(r"\\")[:-1]]
    hechas = []
    for signo, hacer in CUENTA.items():
        monkeypatch.setitem(CUENTA, signo, lambda a, b, signo=signo, hacer=hacer: (
            hechas.append(f"{a} {signo} {b}") or hacer(a, b)))
    assert str(calcular(cuenta)) == filas[-1][2]
    assert [fila[0] for fila in filas[:-1]] == separar(cuenta)
    assert [fila[1] for fila in filas if fila[1]] == hechas
    # Lo que hay en las pilas después de cada paso
    numeros, signos = [], []
    for llega, resuelve, quedan_numeros, quedan_signos in filas:
        if resuelve:
            a, signo, b = resuelve.split()
            assert (numeros[-2:], signos.pop()) == ([a, b], signo)
            numeros[-2:] = [str(eval(resuelve))]
        if llega == ")":
            assert signos.pop() == "("
        elif llega:
            (numeros if llega.isdigit() else signos).append(llega)
        assert (quedan_numeros.split(), quedan_signos.split()) == (numeros, signos)


def test_la_tabla_de_memoria_dice_lo_que_se_mide(monkeypatch):
    monkeypatch.syspath_prepend(str(CODIGO / "python"))
    import memoria

    texto = (LIBRO / "chapters" / "algoritmos.tex").read_text("utf-8")
    tabla = texto[texto.index(r"\label{tab:memoria}"):].split(r"\end{tabular}")[0]
    tamanos = [int(n) for n in re.findall(r"\$n = (\d+)\$", tabla)]
    filas = re.findall(r"\\texttt\{(capicua\\_\w+)\} & (.*?) \\\\", tabla)
    assert tamanos == [400, 800, 1600] and len(filas) == 3
    for nombre, celdas in filas:
        funcion = getattr(memoria, nombre.replace("\\", ""))
        memoria.pico(funcion, [0] * 1600)  # la primera vez Python pide además lo suyo
        for n, celda in zip(tamanos, celdas.split(" & "), strict=True):
            escrito, medido = float(celda.split()[-1].replace(",", ".")), memoria.pico(funcion, [0] * n) / 1000
            if celda.startswith("menos de"):
                assert medido < escrito, (nombre, n, medido)
            elif sys.version_info[:2] == (3, 13):  # la que dice la leyenda
                assert abs(medido - escrito) < max(escrito * 0.005, 0.05), (nombre, n, medido)
            else:
                assert escrito * 0.9 < medido < escrito * 1.1, (nombre, n, medido)


# Palabras que se explican en una sección y se usan también en otras: qué las explica y qué dice dónde.
SE_EXPLICA_EN = {
    r"(?:en|a) binario": (r"\index{binario}", r"\ref{sec:binario}"),
    r"bytes?": (r"\index{byte}", r"\ref{sec:binario}"),
    r"módulos?": (r"\index{modulo@módulo}", r"\ref{sec:modulos}"),
    r"tuplas?": (r"\index{tupla}", r"\ref{sec:atajos}"),
    r"hashables?": (r"\index{hashable}", r"\ref{sec:colecciones}"),
    r"decorador(?:es)?": (r"\index{decorador}", r"\ref{sec:pruebas}"),
    r"generador(?:es)?": (r"\index{generador}", r"\ref{sec:generadores}"),
    r"recursi(?:va|vo|vas|vos|vamente|ón)": (r"\index{recursion@recursión}", r"\ref{sec:mezcla}"),
    r"amortizad[oa]s?": (r"\index{amortizado, costo}", "se explica enseguida"),
}


def primer_uso(palabra, texto):
    """El primer párrafo que la usa fuera de un título o de un trozo de código, o None."""
    for parrafo in re.split(r"\n\s*\n|\\item\b", texto):
        prosa = re.sub(r"\\(?:index|texttt)\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}", "", parrafo)
        prosa = re.sub(r"\\(?:(?:sub)*section|caption|lstinputlisting)\b.*", "", prosa)
        if re.search(rf"\b(?:{palabra})\b", " ".join(prosa.split()), re.IGNORECASE):
            return parrafo


@pytest.mark.parametrize("palabra", SE_EXPLICA_EN)
def test_la_primera_vez_que_se_usa_una_palabra_se_explica_o_se_dice_donde(palabra):
    # «módulo», «tupla» o «byte» aparecían en el capítulo de algoritmos sin decir qué son ni dónde se explican.
    # Mira solo el primer uso: las remisiones que hay más adelante no las vigila.
    texto = "\n\n".join(
        "\n".join(linea for _, linea in lineas_de_codigo_tex(LIBRO / "chapters" / f"{nombre}.tex"))
        for nombre in ("algoritmos", "python", "javascript"))
    parrafo = primer_uso(palabra, texto)
    assert parrafo, "nadie la usa: sácala de la tabla"
    assert any(marca in parrafo for marca in SE_EXPLICA_EN[palabra]), parrafo


def test_el_primer_uso_se_encuentra_como_venga_escrito():
    antes = "\\section{Módulos}\n\nVa \\texttt{módulo}\\index{modulo@módulo}.\n\n"
    for uso in ("Módulo aparte.", "un\nmódulo", "\\emph{módulos}"):
        assert primer_uso(r"módulos?", antes + uso + "\n\notro módulo") == uso
    binario = next(iter(SE_EXPLICA_EN))
    assert primer_uso(binario, "escrito en\nbinario") and primer_uso(binario, "se pasa a binario")
    assert primer_uso(binario, "un árbol binario con claves") is None


def test_la_tabla_del_maximo_por_ventana_sigue_al_codigo(monkeypatch):
    monkeypatch.syspath_prepend(str(CODIGO / "python"))
    import maximos

    texto = (LIBRO / "chapters" / "algoritmos.tex").read_text("utf-8")
    seccion = texto[texto.index(r"\label{sec:maximos}"):texto.index(r"\section{Tablas de Dispersión}")]
    plano = " ".join(seccion.split())
    valores = [int(n) for n in re.search(r"seguidos en \\mbox\{\\texttt\{\[([^]]*)\]", seccion)[1].split(",")]
    k = int(re.search(r"tramo de (\d+) seguidos", seccion)[1])
    tabla = seccion[seccion.index(r"\label{tab:maximos}"):]
    filas = [[" ".join(re.findall(r"\\texttt\{([^}]*)\}", celda)) for celda in fila.split("&")]
             for fila in tabla.split(r"\hline")[2].split(r"\\")[:-1]]
    # Lo que hace el código en cada paso: salen por atrás, entra uno y quizá sale el de adelante
    pasos, atras = [], []

    class Anotada(maximos.deque):
        def quedan(self):
            return " ".join(str(valores[j]) for j in self)

        def pop(self):
            atras.append(str(valores[j := super().pop()]))
            return j

        def append(self, j):
            super().append(j)
            pasos.append([str(valores[j]), " ".join(atras), "", self.quedan()])
            atras.clear()

        def popleft(self):
            j = super().popleft()
            pasos[-1][2:] = [str(valores[j]), self.quedan()]
            return j

    monkeypatch.setattr(maximos, "deque", Anotada)
    resultado = maximos.maximos_por_ventana(valores, k)
    maximos_escritos = [""] * (k - 1) + [str(m) for m in resultado]
    assert filas == [paso + [m] for paso, m in zip(pasos, maximos_escritos, strict=True)]

    def lista(numeros):
        return r"\mbox{\texttt{[" + ", ".join(map(str, numeros)) + "]}}"

    tramos = [lista(valores[i:i + k]) for i in range(len(valores) - k + 1)]
    assert "Los tramos son " + ", ".join(tramos[:-1]) + " y " + tramos[-1] in plano
    assert "y la respuesta es " + lista(resultado) in plano
    assert rf"\caption{{El máximo de cada {k} seguidos en \texttt{{[{', '.join(map(str, valores))}]}}}}" in plano
    # El párrafo que sigue a la tabla: el que sale por delante, cuándo entró y la ventana que queda
    llega, _, delante, *_ = next(fila for fila in filas if fila[2])
    i = valores.index(int(llega))
    assert valores.index(int(delante)) == i - k
    assert (f"Al llegar el {llega}, el {delante} entró hace {k} pasos y ya no está en la ventana "
            + lista(valores[i - k + 1:i + 1])) in plano
