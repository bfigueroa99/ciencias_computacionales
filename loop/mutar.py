#!/usr/bin/env python3
"""Cambia un ejemplo del libro de a una cosa y muestra qué cambios no notan sus pruebas.

    python3 loop/mutar.py burbuja pila

Cada línea que sale es un cambio con el que las pruebas siguen en verde: o falta una prueba, o el cambio no altera
nada (`dato < x` por `dato <= x` cuando la igualdad ya se descartó). Eso lo decide quien lee, y por eso no es parte
de la puerta. Trabaja sobre copias en un directorio temporal: no toca el repo.
"""
import ast
import copy
import os
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EJEMPLOS = Path(__file__).resolve().parent.parent / "book/code/python"
SEGUNDOS = 15  # un cambio puede dejar un ciclo sin fin: si no termina, se notó
MEMORIA = 2 * 1024 ** 3
EN_CURSO = set()  # los pytest que corren, por si hay que cortarlos
CORTADA = threading.Event()

COMPARACIONES = {ast.Lt: ast.LtE, ast.Gt: ast.GtE, ast.Eq: ast.NotEq, ast.Is: ast.IsNot, ast.In: ast.NotIn}
COMPARACIONES |= {b: a for a, b in COMPARACIONES.items()}
OPERACIONES = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.FloorDiv: ast.Mult}


def _variantes(nodo):
    """Pares (qué se cambió, función que lo cambia) para un nodo del árbol."""
    if isinstance(nodo, ast.Compare):
        for i, signo in enumerate(nodo.ops):  # 0 <= i < n son dos
            yield "otra comparación", lambda n, i=i, signo=signo: n.ops.__setitem__(i, COMPARACIONES[type(signo)]())
    elif isinstance(nodo, (ast.BinOp, ast.AugAssign)) and type(nodo.op) in OPERACIONES:
        yield "otra operación", lambda n: setattr(n, "op", OPERACIONES[type(n.op)]())
    elif isinstance(nodo, ast.Constant) and type(nodo.value) is int:
        yield f"{nodo.value} por {nodo.value + 1}", lambda n: setattr(n, "value", n.value + 1)
    elif isinstance(nodo, ast.BoolOp):
        yield "and por or, o al revés", lambda n: setattr(n, "op", ast.Or() if isinstance(n.op, ast.And) else ast.And())
    elif isinstance(nodo, ast.If):
        yield "if que nunca entra", lambda n: setattr(n, "test", ast.Constant(False))
        yield "if que siempre entra", lambda n: setattr(n, "test", ast.Constant(True))


def mutantes(codigo):
    """(línea, qué se cambió, código cambiado) por cada cambio de una sola cosa."""
    arbol = ast.parse(codigo)
    for i, nodo in enumerate(ast.walk(arbol)):
        for que, cambiar in _variantes(nodo):
            copia = copy.deepcopy(arbol)
            cambiar(list(ast.walk(copia))[i])
            yield nodo.lineno, que, ast.unparse(ast.fix_missing_locations(copia))


def pruebas_de(modulo, carpeta):
    """Los test_*.py que importan el módulo."""
    def importa(ruta):
        nodos = list(ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))))
        return any(isinstance(n, ast.ImportFrom) and n.module == modulo for n in nodos) or any(
            isinstance(n, ast.Import) and modulo in [a.name for a in n.names] for n in nodos)
    return [ruta.name for ruta in sorted(carpeta.glob("test_*.py")) if importa(ruta)]


def correr(modulo, codigo, pruebas, carpeta):
    """"verde", "notado" o por qué no se sabe, con este código en lugar del módulo."""
    with tempfile.TemporaryDirectory() as d:
        for ruta in carpeta.glob("*.py"):
            shutil.copy(ruta, d)
        (Path(d) / f"{modulo}.py").write_text(codigo, encoding="utf-8")
        # sesión propia: al terminar se cierra también lo que hayan lanzado las pruebas
        p = subprocess.Popen(
            [sys.executable, "-B", "-m", "pytest", "-xq", "-p", "no:cacheprovider", *pruebas], cwd=d,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
            preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (MEMORIA, MEMORIA)))
        EN_CURSO.add(p.pid)
        if CORTADA.is_set():  # partió justo cuando se cortaba: nadie más lo cerraría
            _cerrar(p.pid)
        try:
            codigo_de_salida = p.wait(SEGUNDOS)
        except subprocess.TimeoutExpired:
            return "notado"
        finally:
            EN_CURSO.discard(p.pid)
            _cerrar(p.pid)
            p.wait()
    # 1: falló una prueba; 2: el módulo ni se pudo importar. Otro código no lo explica el cambio
    return {0: "verde", 1: "notado", 2: "notado"}.get(codigo_de_salida, f"pytest salió con {codigo_de_salida}")


def _cerrar(pid):
    try:
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def correr_todos(modulo, cambios, pruebas, carpeta):
    with ThreadPoolExecutor(os.cpu_count()) as hilos:
        try:
            futuros = [hilos.submit(correr, modulo, codigo, pruebas, carpeta) for _, _, codigo in cambios]
            return [f.result() for f in futuros]
        except BaseException:  # también al cortarla: no quedan procesos ni copias
            CORTADA.set()
            hilos.shutdown(wait=False, cancel_futures=True)
            for pid in list(EN_CURSO):
                _cerrar(pid)
            raise


def main(modulos, carpeta=EJEMPLOS):
    if not modulos:
        print(__doc__)
        return 2
    for modulo in modulos:
        ruta = carpeta / f"{modulo}.py"
        pruebas = pruebas_de(modulo, carpeta) if ruta.is_file() else []
        if not pruebas:
            print(f"{modulo}: no hay ejemplo con ese nombre, o ninguna prueba lo importa")
            return 2
        codigo = ruta.read_text(encoding="utf-8")
        if (salida := correr(modulo, codigo, pruebas, carpeta)) != "verde":
            motivo = "fallan o no terminan" if salida == "notado" else salida
            print(f"{modulo}: sin cambiar nada, sus pruebas no sirven de base ({motivo})")
            return 1
        cambios = list(mutantes(codigo))
        salidas = correr_todos(modulo, cambios, pruebas, carpeta)
        print(f"{modulo}: {len(cambios)} cambios, {salidas.count('verde')} sin notar")
        for (linea, que, _), salida in zip(cambios, salidas):
            if salida != "notado":
                duda = "" if salida == "verde" else f" ({salida})"
                print(f"  línea {linea}, {que}{duda}: {codigo.splitlines()[linea - 1].strip()}")
    return 0


if __name__ == "__main__":
    for señal in (signal.SIGTERM, signal.SIGHUP):  # como Ctrl-C: pasa por los finally
        signal.signal(señal, lambda numero, _: sys.exit(128 + numero))
    sys.exit(main(sys.argv[1:]))
