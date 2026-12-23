"""Los listados de JavaScript del libro, ejecutados con Node.

Van escritos en el capítulo (`lstlisting`), así que se sacan de ahí: lo que se
corre es lo que se lee. Un comentario al final de una línea con `console.log`
dice lo que esa línea escribe, y tiene que ser cierto.

Sin `node` estas pruebas se saltan; la puerta del loop, en cambio, lo exige.
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

CAPITULOS = Path(__file__).resolve().parent.parent / "book" / "chapters"
ABRE = r"\\begin\{lstlisting\}\[language=JavaScript,\s*caption=([^\n]*)\]\n"
LISTADOS = {
    titulo: codigo
    for ruta in sorted(CAPITULOS.glob("*.tex"))
    for titulo, codigo in re.findall(ABRE + r"(.*?)\\end\{lstlisting\}", ruta.read_text(encoding="utf-8"), re.S)
}

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="no hay node")


def correr(tmp_path, codigo):
    ruta = tmp_path / "listado.js"
    ruta.write_text(codigo, encoding="utf-8")
    return subprocess.run(["node", str(ruta)], capture_output=True, text=True, timeout=30)


def listado(palabra):
    """El único listado que tiene esa palabra."""
    encontrados = [c for c in LISTADOS.values() if palabra in c]
    assert len(encontrados) == 1, f"{len(encontrados)} listados con «{palabra}»"
    return encontrados[0]


def anunciado(codigo):
    """Lo que el listado dice que escribe, una pieza por línea de salida."""
    return [
        pieza
        for comentario in re.findall(r"console\.log\(.*\);\s*//\s*(.+)", codigo)
        for pieza in comentario.strip().split(", ")
    ]


def test_se_leen_todos_los_listados_de_javascript():
    texto = "".join(r.read_text(encoding="utf-8") for r in CAPITULOS.glob("*.tex"))
    assert len(LISTADOS) == len(re.findall(r"\\begin\{lstlisting\}[^\n]*JavaScript", texto)) > 0


@pytest.mark.parametrize("titulo", LISTADOS)
def test_cada_listado_esta_bien_escrito(titulo, tmp_path):
    ruta = tmp_path / "listado.js"
    ruta.write_text(LISTADOS[titulo], encoding="utf-8")
    r = subprocess.run(["node", "--check", str(ruta)], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr


@pytest.mark.parametrize("titulo", [t for t, c in LISTADOS.items() if anunciado(c)])
def test_lo_que_anuncia_el_comentario_es_lo_que_escribe(titulo, tmp_path):
    r = correr(tmp_path, LISTADOS[titulo])
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == anunciado(LISTADOS[titulo])


def test_el_temporizador_escribe_al_final(tmp_path):
    assert correr(tmp_path, listado("setTimeout")).stdout.split() == ["uno", "dos", "tres"]


def test_sin_punto_y_coma_las_dos_lineas_son_una(tmp_path):
    r = correr(tmp_path, listado("const a = 1\n"))
    assert r.returncode != 0
    assert "TypeError: 1 is not a function" in r.stderr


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


def test_el_contador_cuenta_los_clics(tmp_path):
    clics = "elementos['#sumar'].click(); elementos['#sumar'].click();"
    salida = "console.log(typeof total.textContent, total.textContent);"
    r = correr(tmp_path, DOM % CON_LOS_DOS + listado("addEventListener") + clics + salida)
    assert r.stdout.split() == ["string", "2"], r.stderr


def test_el_contador_no_falla_si_falta_un_elemento(tmp_path):
    r = correr(tmp_path, DOM % "{}" + listado("addEventListener"))
    assert r.returncode == 0, r.stderr
