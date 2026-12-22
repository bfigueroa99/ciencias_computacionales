from mezcla import ordenar_mezcla

# (nombre, curso), en el orden en que llegaron
ALUMNOS = [("Diego", "1A"), ("Beto", "1B"), ("Ana", "1A"), ("Elisa", "1B"), ("Carla", "1A")]


def por_curso_y_nombre(alumnos, ordenar=ordenar_mezcla):
    """Ordena por curso y, dentro de cada curso, por nombre, en dos pasadas.

    Primero por el criterio secundario (nombre), después por el principal
    (curso). Funciona solo si 'ordenar' es estable: la segunda pasada deja
    en el orden de la primera a los alumnos del mismo curso.
    """
    por_nombre = ordenar(alumnos, clave=lambda alumno: alumno[0])
    return ordenar(por_nombre, clave=lambda alumno: alumno[1])
