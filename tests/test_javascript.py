"""Los listados de JavaScript del libro, ejecutados con Node.

Van escritos en el capítulo (`lstlisting`), así que se sacan de ahí: lo que se
corre es lo que se lee. Todos se ejecutan, y lo que escriben tiene que ser lo
que anuncian sus comentarios (`console.log(x); // 3`) o lo que se anota aquí en
SIN_COMENTARIO. Un listado que necesita otra cosa va en APARTE, con su prueba.

Sin `node` estas pruebas se saltan; la puerta del loop, en cambio, lo exige.
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

LIBRO = Path(__file__).resolve().parent.parent / "book"
# Sin tocar el texto: dentro de un listado, % no es un comentario de TeX sino el resto de una división.
TEX = {r: r.read_text(encoding="utf-8") for r in sorted(LIBRO.rglob("*.tex"))}
LISTADO = re.compile(r"^\\begin\{lstlisting\}\[language=(\w+), caption=([^\n]*)\]\n(.*?)^\\end\{lstlisting\}", re.S | re.M)
DE_ARCHIVO = re.compile(r"^\\lstinputlisting\[language=Python, [^\n]*\]\{code/python/\w+\.py\}$", re.M)
LISTADOS = [(titulo, codigo) for texto in TEX.values() for lenguaje, titulo, codigo in LISTADO.findall(texto)
            if lenguaje == "JavaScript"]

SIN_COMENTARIO = {
    'setTimeout(() => console.log("tres"), 0)': ["uno", "dos", "tres"],
    "¡Hola, Mundo!": ["¡Hola, Mundo!"],
}
# El que falla a propósito, el que solo define y el que necesita una página.
APARTE = ("const a = 1\n", "function triple", "document.querySelector")

con_node = pytest.mark.skipif(not shutil.which("node"), reason="no hay node")


def correr(tmp_path, codigo):
    ruta = tmp_path / "listado.js"
    ruta.write_text(codigo, encoding="utf-8")
    return subprocess.run(["node", str(ruta)], capture_output=True, text=True, timeout=30)


def listado(palabra):
    """El único listado que tiene esa palabra."""
    encontrados = [c for _, c in LISTADOS if palabra in c]
    assert len(encontrados) == 1, f"{len(encontrados)} listados con «{palabra}»"
    return encontrados[0]


ANUNCIO = re.compile(r"console\.log\(.*\);?\s*//\s*(.+)")


def anunciado(codigo):
    """Lo que el listado dice que escribe, una pieza por línea de salida."""
    for palabra, salida in SIN_COMENTARIO.items():
        if palabra in codigo:
            return salida
    return [pieza for c in ANUNCIO.findall(codigo) for pieza in c.strip().split(", ")]


def test_no_hay_un_listado_que_esta_prueba_no_vea():
    # Con otra forma de escribirlo (sin lenguaje, en minúscula, desde un archivo) pasaría sin probarse.
    assert LISTADOS
    for ruta, texto in TEX.items():
        if ruta.name == "preamble.tex":
            continue  # define los estilos; no tiene listados
        listados = LISTADO.findall(texto)
        assert len(listados) == texto.count(r"\begin{lstlisting}"), f"{ruta.name}: va [language=…, caption=…], en una línea"
        assert len(DE_ARCHIVO.findall(texto)) == texto.count(r"\lstinputlisting"), f"{ruta.name}: un archivo que nadie prueba"
        assert not re.search(r"\\lstset|\\begin\{(verbatim|minted)", texto), ruta.name
        for lenguaje, titulo, codigo in listados:
            assert lenguaje in ("Python", "JavaScript"), titulo
            if lenguaje == "Python":
                compile(codigo, titulo, "exec")


def test_los_que_se_tratan_aparte_existen():
    for palabra in (*SIN_COMENTARIO, *APARTE):
        listado(palabra)


@con_node
@pytest.mark.parametrize("titulo, codigo", [x for x in LISTADOS if not any(p in x[1] for p in APARTE)])
def test_corre_y_escribe_lo_que_anuncia(titulo, codigo, tmp_path):
    r = correr(tmp_path, codigo)
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == anunciado(codigo) != [], "un listado que no escribe nada va en APARTE"
    if not any(p in codigo for p in SIN_COMENTARIO):
        assert codigo.count("console.log(") == len(ANUNCIO.findall(codigo)), "un console.log sin comentario"


@con_node
def test_sin_punto_y_coma_las_dos_lineas_son_una(tmp_path):
    r = correr(tmp_path, listado("const a = 1\n"))
    assert r.returncode != 0
    assert "TypeError: 1 is not a function" in r.stderr


@con_node
def test_las_dos_formas_de_escribir_una_funcion(tmp_path):
    codigo = listado("function triple") + "console.log(triple(2), doble(2));"
    assert correr(tmp_path, codigo).stdout.split() == ["6", "4"]


# Un DOM mínimo: solo lo que usa el contador.
DOM = """
const elementos = %s;
const document = { querySelector: (selector) => elementos[selector] ?? null };
"""
CON_LOS_DOS = """{
  "#sumar": { addEventListener(tipo, f) { this[tipo] = f; } },
  "#total": { textContent: "0" },
}"""


@con_node
def test_el_contador_cuenta_los_clics(tmp_path):
    clics = "elementos['#sumar'].click(); elementos['#sumar'].click();"
    salida = "console.log(typeof total.textContent, total.textContent);"
    r = correr(tmp_path, DOM % CON_LOS_DOS + listado("addEventListener") + clics + salida)
    assert r.stdout.split() == ["string", "2"], r.stderr


@con_node
@pytest.mark.parametrize("falta", ["#sumar", "#total"])
def test_el_contador_no_falla_si_falta_un_elemento(falta, tmp_path):
    r = correr(tmp_path, DOM % CON_LOS_DOS + f"delete elementos['{falta}'];" + listado("addEventListener")
               + "elementos['#sumar']?.click?.();")
    assert r.returncode == 0, r.stderr
