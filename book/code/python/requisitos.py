from collections import deque

# Cada curso con los que hay que aprobar antes (una malla chica, inventada)
MALLA = {
    "Tesis": ["Algoritmos", "Datos"],
    "Algoritmos": ["Estructuras", "Cálculo"],
    "Datos": ["Estructuras"],
    "Estructuras": ["Programación"],
    "Programación": [],
    "Cálculo": [],
}


def orden_topologico(requisitos):
    """Todos los cursos, cada uno después de sus requisitos: O(V + E).

    Todo requisito tiene que estar también como curso, aunque no pida nada.
    """
    abre = {curso: [] for curso in requisitos}  # las flechas al revés: a cuáles sirve
    faltan = {curso: len(previos) for curso, previos in requisitos.items()}
    for curso, previos in requisitos.items():
        for previo in previos:
            abre[previo].append(curso)
    listos = deque(curso for curso in requisitos if faltan[curso] == 0)
    orden = []
    while listos:
        curso = listos.popleft()
        orden.append(curso)
        for otro in abre[curso]:
            faltan[otro] -= 1
            if faltan[otro] == 0:  # era el último que le faltaba
                listos.append(otro)
    if len(orden) < len(requisitos):
        raise ValueError("hay un ciclo: algunos cursos se esperan entre sí")
    return orden


def semestres(requisitos):
    """El primer semestre en que se puede tomar cada curso, sin tope de cursos."""
    semestre = {}
    for curso in orden_topologico(requisitos):  # sus requisitos ya están
        semestre[curso] = 1 + max((semestre[p] for p in requisitos[curso]), default=0)
    return semestre
