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
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EJEMPLOS = Path(__file__).resolve().parent.parent / "book/code/python"
SEGUNDOS = 15  # un cambio puede dejar un ciclo sin fin: si no termina, se notó
MEMORIA = 2 * 1024 ** 3

COMPARACIONES = {ast.Lt: ast.LtE, ast.Gt: ast.GtE, ast.Eq: ast.NotEq, ast.Is: ast.IsNot, ast.In: ast.NotIn}
COMPARACIONES |= {b: a for a, b in COMPARACIONES.items()}
OPERACIONES = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.FloorDiv: ast.Mult}


def _variantes(nodo):
    """Pares (qué se cambió, función que lo cambia) para un nodo del árbol."""
    if isinstance(nodo, ast.Compare) and type(nodo.ops[0]) in COMPARACIONES:
        yield "otra comparación", lambda n: n.ops.__setitem__(0, COMPARACIONES[type(n.ops[0])]())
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


def pasan(modulo, codigo, pruebas, carpeta):
    """¿Quedan en verde las pruebas con este código en lugar del módulo?"""
    with tempfile.TemporaryDirectory() as d:
        for ruta in carpeta.glob("*.py"):
            shutil.copy(ruta, d)
        (Path(d) / f"{modulo}.py").write_text(codigo, encoding="utf-8")
        try:
            return subprocess.run(
                [sys.executable, "-B", "-m", "pytest", "-xq", "-p", "no:cacheprovider", *pruebas], cwd=d,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=SEGUNDOS,
                preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (MEMORIA, MEMORIA))).returncode == 0
        except subprocess.TimeoutExpired:
            return False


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
        if not pasan(modulo, codigo, pruebas, carpeta):
            print(f"{modulo}: sus pruebas ya fallan sin cambiar nada")
            return 1
        cambios = list(mutantes(codigo))
        with ThreadPoolExecutor(os.cpu_count()) as hilos:
            verdes = list(hilos.map(lambda c: pasan(modulo, c[2], pruebas, carpeta), cambios))
        print(f"{modulo}: {len(cambios)} cambios, {sum(verdes)} sin notar")
        for (linea, que, _), verde in zip(cambios, verdes):
            if verde:
                print(f"  línea {linea}, {que}: {codigo.splitlines()[linea - 1].strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
