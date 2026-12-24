"""Los listados de JavaScript del libro, ejecutados con Node.

Van escritos en el capítulo (`lstlisting`), así que se sacan de ahí: lo que se
corre es lo que se lee. Todos se ejecutan, y lo que escriben tiene que ser lo
que anuncian sus comentarios (`console.log(x); // 3`) o lo que se anota aquí en
SALIDA. Un listado que necesita otra cosa va en APARTE, con su prueba.

Sin `node` estas pruebas se saltan; la puerta del loop, en cambio, lo exige.
"""

import inspect
import json
import os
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

# Los que no anuncian su salida línea por línea y en orden: aquí va entera.
SALIDA = {
    'setTimeout(() => console.log("tres"), 0)': ["uno", "dos", "tres"],
    "¡Hola, Mundo!": ["¡Hola, Mundo!"],
    '"mientras tanto"': ["antes", "mientras tanto", "después, Ana"],
}
# Los que no se pueden correr solos, y la prueba de cada uno.
APARTE = {
    "const a = 1\n": "test_sin_punto_y_coma_las_dos_lineas_son_una",  # falla a propósito
    "function triple": "test_las_dos_formas_de_escribir_una_funcion",  # solo define
    "document.querySelector": "test_el_contador_cuenta_los_clics",  # necesita una página
    "export function promedio": "test_los_dos_modulos_corren_juntos",  # uno necesita al otro
    "import { calculados, promedio }": "test_los_dos_modulos_corren_juntos",
}

con_node = pytest.mark.skipif(not shutil.which("node"), reason="no hay node")


def correr(tmp_path, codigo):
    ruta = tmp_path / "listado.js"
    ruta.write_text(codigo, encoding="utf-8")
    return subprocess.run(["node", str(ruta)], capture_output=True, text=True, timeout=30,
                          env={**os.environ, "FORCE_COLOR": "0"})


def listado(palabra):
    """El único listado que tiene esa palabra."""
    encontrados = [c for _, c in LISTADOS if palabra in c]
    assert len(encontrados) == 1, (f"{len(encontrados)} listados con «{palabra}»: en este archivo, elige para cada uno un "
                                   "texto que solo él tenga")
    return encontrados[0]


ANUNCIO = re.compile(r"console\.log\(.*\);?\s*//\s*(.+)")


def falta_en_la_salida(codigo, lineas):
    """Por qué la salida no es la que el listado anuncia, o "" si calza."""
    comentarios = [c.strip() for c in ANUNCIO.findall(codigo)]
    for palabra, salida in SALIDA.items():
        if palabra in codigo:
            if lineas != salida:
                return f"escribe {lineas} y SALIDA dice {salida}"
            if comentarios and sorted(comentarios) != sorted(lineas):
                return f"escribe {lineas} y los comentarios dicen {comentarios}"
            return ""
    if not lineas:
        return "no escribe nada: agrégale un console.log con su comentario, o una prueba propia y anótala en APARTE"
    if codigo.count("console.log(") != len(comentarios):
        return "hay un console.log sin su comentario en la misma línea (// 3); si no puede llevarlo, anótalo en SALIDA"
    i = 0
    for c in comentarios:
        # Dentro de un ciclo, una sola línea escribe varias: se anuncian separadas por «, ».
        esperado = [c] if lineas[i:i + 1] == [c] else c.split(", ")
        if lineas[i:i + len(esperado)] != esperado:
            return (f"el comentario dice «{c}» y escribe {lineas[i:i + len(esperado)]}; "
                    "si está bien y solo cambia el orden (una promesa, un ciclo), anótalo en SALIDA")
        i += len(esperado)
    return f"escribe de más: {lineas[i:]}" if lineas[i:] else ""


def test_no_hay_un_listado_que_esta_prueba_no_vea():
    # Con otra forma de escribirlo (sin lenguaje, en minúscula, desde un archivo) pasaría sin probarse.
    assert LISTADOS
    for ruta, texto in TEX.items():
        if ruta.name == "preamble.tex":
            continue  # define los estilos; no tiene listados
        listados = LISTADO.findall(texto)
        assert len(listados) == texto.count(r"\begin{lstlisting}"), f"{ruta.name}: va [language=…, caption=…], en una línea"
        assert len(DE_ARCHIVO.findall(texto)) == texto.count(r"\lstinputlisting"), f"{ruta.name}: un archivo que nadie prueba"
        assert not re.search(r"\\lstset|\\begin\{(verbatim|minted|alltt)", texto, re.I), ruta.name
        for lenguaje, titulo, codigo in listados:
            assert lenguaje in ("Python", "JavaScript"), titulo
            if lenguaje == "Python":
                exec(compile(codigo, titulo, "exec"), {"__name__": "__main__"})  # JavaScript rotulado Python falla aquí


def test_los_que_se_tratan_aparte_existen_y_tienen_su_prueba():
    for palabra in (*SALIDA, *APARTE):
        listado(palabra)
    for palabra, prueba in APARTE.items():
        pedidos = re.findall(r"listado\((\".*?\")\)", inspect.getsource(globals()[prueba]))
        assert any(listado(json.loads(p)) == listado(palabra) for p in pedidos), f"{prueba} no corre «{palabra}»"


@pytest.mark.parametrize("codigo, lineas, motivo", [
    ("console.log([2, 4]); // [ 2, 4 ]", ["[ 2, 4 ]"], ""),
    ("console.log(x); // hola, Ana\nconsole.log(y) // 3", ["hola, Ana", "3"], ""),
    ("for (const x of a) console.log(x); // 1, 2", ["1", "2"], ""),
    ("console.log(1 + 1); // 3", ["2"], "dice «3»"),
    ("console.log(1);\nconsole.log(2); // 2", ["1", "2"], "sin su comentario"),
    ("const f = 1;", [], "no escribe nada"),
    ("for (const x of a) console.log(x); // 1", ["1", "2"], "de más"),
])
def test_como_se_compara_la_salida(codigo, lineas, motivo):
    falta = falta_en_la_salida(codigo, lineas)
    assert motivo in falta and bool(motivo) == bool(falta)


@con_node
@pytest.mark.parametrize("titulo, codigo", [x for x in LISTADOS if not any(p in x[1] for p in APARTE)])
def test_corre_y_escribe_lo_que_anuncia(titulo, codigo, tmp_path):
    r = correr(tmp_path, codigo)
    assert not r.stderr and r.returncode == 0, (
        f"{r.stderr}\nSi falla a propósito o necesita una página, anótalo en APARTE con su prueba")
    falta = falta_en_la_salida(codigo, r.stdout.splitlines())
    assert not falta, falta


@con_node
def test_dos_esperas_juntas_tardan_lo_que_la_mas_lenta(tmp_path):
    codigo = listado("Promise.all").replace("console.log(seguidas > juntas)", "console.log(seguidas, juntas)")
    _, tiempos = correr(tmp_path, codigo).stdout.splitlines()
    seguidas, juntas = map(int, tiempos.split())
    assert seguidas >= 175  # 100 + 80
    assert 95 <= juntas < 170  # la más lenta, 100; una tras otra serían 180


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


def correr_modulos(tmp_path, principal, notas=None):
    """Corre ``principal`` como main.js, junto a notas.js y con el package.json que dice el libro."""
    paquete = '{"type": "module"}'
    escrito = paquete.replace('"', r"\textquotedbl{}")
    assert dice(r"\texttt{\{" + escrito[1:-1] + r"\}}")
    (tmp_path / "package.json").write_text(paquete, encoding="utf-8")
    (tmp_path / "notas.js").write_text(notas or listado("export function promedio"), encoding="utf-8")
    (tmp_path / "main.js").write_text(principal, encoding="utf-8")
    return subprocess.run(["node", "main.js"], cwd=tmp_path, capture_output=True, text=True, timeout=30)


@con_node
def test_los_dos_modulos_corren_juntos(tmp_path):
    codigo = listado("import { calculados, promedio }")
    r = correr_modulos(tmp_path, codigo, notas=listado("export function promedio"))
    assert not falta_en_la_salida(codigo, r.stdout.splitlines()), r.stderr


@con_node
@pytest.mark.parametrize("codigo, error", [
    ('import { redondeo } from "./notas.js";', "SyntaxError"),
    ('import { calculados } from "./notas.js"; calculados = 9;', "TypeError"),
    ('import { promedio } from "./notas";', "ERR_MODULE_NOT_FOUND"),
    ('import { promedio } from "notas.js";', "Cannot find package"),
])
def test_lo_que_un_modulo_no_deja_hacer(codigo, error, tmp_path):
    r = correr_modulos(tmp_path, 'console.log("corre");' + codigo)
    assert r.returncode != 0 and error in r.stderr
    assert dice(r"Pedir \texttt{redondeo} es un \texttt{SyntaxError}")
    assert dice(r"\texttt{calculados = 9}} en \texttt{main.js} es un \texttt{TypeError}")
    # Todo se revisa al cargar; solo la asignación espera a que el programa llegue a ella.
    assert r.stdout.split() == (["corre"] if error == "TypeError" else [])


@con_node
def test_lo_que_se_exporta_por_omision_va_sin_llaves(tmp_path):
    (tmp_path / "otro.js").write_text("export default function promedio() { return 7; }", encoding="utf-8")
    r = correr_modulos(tmp_path, 'import calcular from "./otro.js"; console.log(calcular());')
    assert r.stdout.split() == ["7"], r.stderr


@con_node
def test_un_modulo_corre_una_vez_aunque_lo_importen_dos(tmp_path):
    (tmp_path / "otro.js").write_text('import { promedio } from "./notas.js"; promedio([4]);', encoding="utf-8")
    r = correr_modulos(tmp_path, 'import "./otro.js"; import * as notas from "./notas.js"; console.log(notas.calculados);')
    assert r.stdout.split() == ["1"], r.stderr  # la cuenta de otro.js: es el mismo módulo


@con_node
def test_la_tabla_con_python_dice_lo_mismo_en_los_dos(tmp_path):
    tabla = re.search(r"\\label\{tab:jspython\}.*?\\end\{table\}", TEX[LIBRO / "chapters" / "javascript.tex"], re.S)[0]
    signos = {"textquotedbl": '"', "textless": "<", "textgreater": ">", "textasciigrave": "`", "textbar": "|"}

    def codigo(celda):
        texto = re.fullmatch(r"\\texttt\{(.*)\}", celda.strip())[1]
        for orden, signo in signos.items():
            texto = texto.replace(f"\\{orden}{{}}", signo)
        return re.sub(r"\\([{}%_&$])", r"\1", texto)

    filas = [[codigo(c) for c in re.split(r"(?<!\\)&", fila.removesuffix("\\\\"))]
             for fila in tabla.splitlines() if "\\texttt" in fila]
    assert len(filas) == 8
    r = correr(tmp_path, "".join(f"console.log(JSON.stringify([{js}, {da}]));\n" for _, js, da in filas))
    assert r.returncode == 0, r.stderr
    for (python, js, da), linea in zip(filas, r.stdout.splitlines(), strict=True):
        valor = json.dumps(eval(python))  # como texto: en Python, 1 == True
        assert [json.dumps(x) for x in json.loads(linea)] == [valor, valor], (python, js, da)


CUENTAS = """
class Cuenta { #saldo = 1; get saldo() { return this.#saldo; } cambiar() { this.saldo = 5; } }
class Otra extends Cuenta {}
class SinSuper extends Cuenta { constructor() { this.x = 1; } }
const c = new Otra();
function pasa(f) { try { return String(f()); } catch (error) { return error.name; } }
"""


@con_node
@pytest.mark.parametrize("frase, codigo, da", [
    (r"Olvidar el \texttt{new} da \texttt{TypeError}", "Cuenta()", "TypeError"),
    ("Asignar a una propiedad que solo tiene \\texttt{get} no hace nada y no avisa", "{ c.saldo = 5; return c.saldo; }", "1"),
    ("dentro de una clase, sí lanza", "c.cambiar()", "TypeError"),
    ("se busca en la de arriba", "c.saldo", "1"),
    (r"\texttt{super(\ldots)} va antes de tocar \texttt{this}; en Python se puede olvidar, y aquí es un error", "new SinSuper()", "ReferenceError"),
    (r"Llamado suelto, el \texttt{this} de un método de clase es \texttt{undefined}", "{ class A { ver() { return this; } } const { ver } = new A(); return ver(); }", "undefined"),
    ("sería otra variable", "{ class A { x = 1; ver() { return typeof x; } } return new A().ver(); }", "undefined"),
])
def test_lo_que_el_texto_dice_de_las_clases(frase, codigo, da, tmp_path):
    assert dice(frase)
    r = correr(tmp_path, CUENTAS + f"console.log(pasa(() => {codigo}));")
    assert r.stdout.strip() == da, r.stderr


def dice(frase):
    return frase in " ".join(TEX[LIBRO / "chapters" / "javascript.tex"].split())


@con_node
def test_un_metodo_entregado_a_settimeout_no_falla_ni_cambia_la_cuenta(tmp_path):
    assert dice(r"\texttt{setTimeout} pone otro objeto, y ahí \texttt{this.saldo -= 100} no falla ni cambia la cuenta")
    r = correr(tmp_path, """
class Cuenta { saldo = 1000; girar() { console.log(typeof this, this === cuenta); this.saldo -= 100; } }
const cuenta = new Cuenta();
setTimeout(cuenta.girar, 0);
setTimeout(() => console.log(cuenta.saldo), 20);
""")
    assert r.returncode == 0 and r.stdout.split() == ["object", "false", "1000"], r.stderr


@con_node
def test_en_un_modulo_cambiar_lo_que_solo_tiene_get_lanza(tmp_path):
    assert dice(r"En un módulo (sección~\ref{sec:jsmodulos}), o dentro de una clase, sí lanza \texttt{TypeError}")
    # node toma como módulo un archivo .mjs
    (tmp_path / "m.mjs").write_text(CUENTAS + "console.log(pasa(() => { c.saldo = 5; }));", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "m.mjs")], capture_output=True, text=True, timeout=30)
    assert r.stdout.strip() == "TypeError", r.stderr


@con_node
def test_lo_privado_fuera_de_la_clase_no_deja_empezar_el_programa(tmp_path):
    assert dice("usarlo fuera de la clase es un error de sintaxis, y el programa ni siquiera empieza")
    r = correr(tmp_path, 'console.log("antes");' + CUENTAS + "c.#saldo;")
    assert r.stdout == "" and "SyntaxError" in r.stderr


def test_en_python_se_puede_olvidar_super_y_un_metodo_recuerda_su_objeto():
    assert dice("en Python se puede olvidar, y aquí es un error")
    assert dice(r"En Python no pasa, porque \texttt{beto.puede\_girar} ya recuerda de quién es")

    class Cuenta:
        def __init__(self):
            self.saldo = 1

        def ver(self):
            return self.saldo

    class SinSuper(Cuenta):
        def __init__(self):
            self.otra = 1

    assert not hasattr(SinSuper(), "saldo")
    suelto = Cuenta().ver
    assert suelto() == 1
