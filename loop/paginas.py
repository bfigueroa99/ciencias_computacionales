#!/usr/bin/env python3
"""Dice en qué páginas del PDF cae lo que cambió respecto de dev, y las deja como imágenes para mirarlas.

    python3 loop/paginas.py                    # en una carpeta temporal, la misma cada vez
    python3 loop/paginas.py /tmp/otra-carpeta

La puerta comprueba que el libro compile y que nada se salga del margen, pero no ve un signo que se pierde, un listado
cortado en mal lugar o una figura que se pisa: eso se mira. Cuenta también lo que está sin commitear. No toca el repo.
"""
import argparse
import gzip
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PUNTOS = 110  # por pulgada: se leen los listados y la página cabe entera en la pantalla


def sh(*args, cwd):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, errors="replace", timeout=600)


def lineas_cambiadas(diff):
    """{ruta: líneas de la versión nueva} de un `git diff -U0`. Donde solo se borró quedan las dos vecinas."""
    cambios, ruta = {}, None
    for linea in diff.splitlines():
        if linea.startswith("+++ "):
            ruta = linea[6:].rstrip("\t") if linea.startswith("+++ b/") else None  # /dev/null: se borró entero
        elif ruta and (m := re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", linea)):
            inicio, cuantas = int(m[1]), int(m[2] or 1)
            cambios.setdefault(ruta, set()).update(range(inicio, inicio + (cuantas or 2)))
    return cambios


def lineas_por_pagina(synctex, libro):
    """{ruta desde el libro: {línea: páginas}} de un .synctex sin comprimir. Las líneas son las que TeX anotó."""
    nombres, donde, pagina = {}, {}, None
    for linea in synctex.splitlines():
        if linea.startswith("Input:"):
            _, numero, ruta = linea.split(":", 2)
            ruta = Path(ruta).resolve()
            if ruta.is_relative_to(libro.resolve()):
                nombres[numero] = ruta.relative_to(libro.resolve()).as_posix()
        elif m := re.match(r"\{(\d+)$", linea):
            pagina = int(m[1])
        elif (m := re.match(r"[\[(hvxkgr$](\d+),(\d+)", linea)) and m[1] in nombres:
            donde.setdefault(nombres[m[1]], {}).setdefault(int(m[2]), set()).add(pagina)
    return donde


def paginas_de(lineas, anotadas):
    """Las páginas de esas líneas. TeX no anota todas (un \\label, el principio de un párrafo): vale la que sigue."""
    paginas = set()
    for linea in lineas:
        siguiente = min((n for n in anotadas if n >= linea), default=max(anotadas))
        paginas |= anotadas[siguiente]
    return paginas


def main(args, raiz=RAIZ):
    opciones = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    propia = "paginas-libro-" + hashlib.sha256(str(raiz.resolve()).encode()).hexdigest()[:8]  # cada clon, la suya
    opciones.add_argument("carpeta", nargs="?", type=Path, default=Path(tempfile.gettempdir()) / propia)
    destino = opciones.parse_args(args).carpeta.resolve()
    if destino.is_relative_to(raiz.resolve()):
        print("esa carpeta está dentro del repo: elige otra")
        return 1
    if destino.exists() and not destino.is_dir():
        print(f"{destino} no es una carpeta")
        return 1
    if not shutil.which("latexmk"):
        print("no hay latexmk: python3 loop/loop.py entorno --instalar")
        return 1
    libro = raiz / "book"
    base = sh("git", "merge-base", "HEAD", "origin/dev", cwd=raiz)
    if base.returncode:
        print("no encuentro origin/dev: python3 loop/loop.py entorno")
        return 1
    base = base.stdout.strip()
    diff = sh("git", "-c", "core.quotePath=false", "diff", "-U0", "--no-renames", "--no-ext-diff", "--no-color",
              "--src-prefix=a/", "--dst-prefix=b/", base, "--", "book", cwd=raiz).stdout
    cambios = lineas_cambiadas(diff)
    for ruta in sh("git", "diff", "--name-only", "-z", "--no-renames", base, "--", "book", cwd=raiz).stdout.split("\0"):
        if ruta:
            cambios.setdefault(ruta, set())  # lo que se borró entero o no es texto no trae líneas
    for ruta in sh("git", "ls-files", "-o", "-z", "--exclude-standard", "--", "book", cwd=raiz).stdout.split("\0"):
        if (raiz / ruta).is_file():
            cambios[ruta] = set(range(1, (raiz / ruta).read_bytes().count(b"\n") + 2))
    if not cambios:
        print("nada cambió en book/")
        return 0

    destino.mkdir(parents=True, exist_ok=True)
    for vieja in destino.glob("pagina-*.png"):
        vieja.unlink()
    # -g: compila aunque crea que está al día, porque lo que había puede ser de otro clon, con otras rutas.
    r = sh("latexmk", "-g", "-pdf", "-synctex=1", "-interaction=nonstopmode", "-halt-on-error", f"-outdir={destino}",
           "main.tex", cwd=libro)
    if r.returncode:
        print("el libro no compila: python3 loop/loop.py puerta dice por qué")
        return 1

    donde = lineas_por_pagina(gzip.decompress((destino / "main.synctex.gz").read_bytes()).decode(errors="replace"), libro)
    todas = set()
    for ruta, lineas in sorted(cambios.items()):
        anotadas = donde.get(ruta.removeprefix("book/"))
        if anotadas and lineas:
            paginas = paginas_de(lineas, anotadas)
            todas |= paginas
            print(f"{ruta}: {', '.join(map(str, sorted(paginas)))}")
        elif ruta.startswith("book/structure/"):
            print(f"{ruta}: puede cambiar cualquier página")
        elif not (raiz / ruta).exists():
            print(f"{ruta}: se borró")
        else:
            print(f"{ruta}: no encuentro su página")
    if re.search(r"^[-+].*\\(chapter|(sub)*section|caption)\b", diff, re.M):
        print("cambió un título o una leyenda: mira también el índice")
    print(f"PDF: {destino / 'main.pdf'}")
    if not shutil.which("pdftoppm"):
        print("sin pdftoppm no hay imágenes (viene en poppler-utils): abre el PDF en esas páginas")
        return 0
    for p in sorted(todas):
        r = sh("pdftoppm", "-r", str(PUNTOS), "-f", str(p), "-l", str(p), "-singlefile", "-png", destino / "main.pdf",
               destino / f"pagina-{p:03}", cwd=raiz)
        if r.returncode:
            print(f"pdftoppm falló en la página {p}: {r.stderr.strip()}")
            return 1
    print(f"{len(list(destino.glob('pagina-*.png')))} imágenes: {destino / 'pagina-*.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
