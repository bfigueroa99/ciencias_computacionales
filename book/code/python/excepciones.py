class NotaInvalida(ValueError):
    """Un error propio: el nombre dice qué pasó."""


def leer_nota(texto):
    """Convierte un texto en una nota de 1.0 a 7.0."""
    try:
        nota = float(texto)
    except ValueError as error:
        raise NotaInvalida(f"no es un número: {texto!r}") from error
    if not 1.0 <= nota <= 7.0:
        raise NotaInvalida(f"fuera de escala: {nota}")
    return nota


def leer_notas(ruta):
    """Lee una nota por línea; una línea en blanco es un error.

    with cierra el archivo aunque algo falle.
    """
    with open(ruta, encoding="utf-8") as archivo:
        return [leer_nota(linea.strip()) for linea in archivo]


def promedio_del_archivo(ruta):
    """El promedio, o None si el archivo no existe o está vacío.

    Una nota inválida no se esconde: el error sigue hacia quien llamó.
    """
    try:
        notas = leer_notas(ruta)
    except FileNotFoundError:
        return None
    if not notas:
        return None
    return sum(notas) / len(notas)


class Seguimiento:
    """Un contexto hecho a mano: anota cuándo entra y cuándo sale."""

    def __init__(self):
        self.pasos = []

    def __enter__(self):  # al empezar el with
        self.pasos.append("entra")
        return self

    def __exit__(self, tipo, error, traza):  # al salir, haya error o no
        self.pasos.append("sale" if error is None else f"sale por {tipo.__name__}")
        return False  # False: el error sigue su camino


def anotar_pasos(texto, pasos):
    """Anota en pasos el orden en que corren try, except, else y finally."""
    pasos.append("try")
    try:
        leer_nota(texto)
    except NotaInvalida:
        pasos.append("except")
    else:
        pasos.append("else")  # solo si no hubo error
    finally:
        pasos.append("finally")  # siempre, también si el error sigue de largo
