import json
from pathlib import Path


def anotar(ruta, linea):
    """Agrega una línea al final; si el archivo no existe, lo crea."""
    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(f"{linea}\n")  # write no agrega el salto


def buscar(ruta, palabra):
    """Las líneas que traen la palabra, cada una con su número, desde 1."""
    with open(ruta, encoding="utf-8") as archivo:
        return [(numero, linea.removesuffix("\n"))
                for numero, linea in enumerate(archivo, start=1) if palabra in linea]


def guardar(ruta, datos):
    """Guarda como JSON. Si algo falla, queda entero lo que había."""
    aparte = Path(f"{ruta}.nuevo")
    texto = json.dumps(datos, ensure_ascii=False, indent=2)
    aparte.write_text(texto, encoding="utf-8")
    aparte.replace(ruta)  # le pone el nombre bueno, ya completo


def cargar(ruta, si_no_existe=None):
    """Lo que se guardó. Un archivo dañado es un error, no un archivo vacío."""
    try:
        texto = Path(ruta).read_text(encoding="utf-8")
    except FileNotFoundError:
        return si_no_existe
    return json.loads(texto)
