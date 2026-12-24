from dataclasses import dataclass, field


@dataclass(frozen=True)
class Evaluacion:
    """Una nota de un alumno. No se cambia: se hace otra."""

    alumno: str
    nota: float
    ramo: str = "sin ramo"


@dataclass
class Curso:
    nombre: str
    evaluaciones: list[Evaluacion] = field(default_factory=list)  # una nueva cada vez

    def mejor(self) -> Evaluacion | None:
        """La de nota más alta, o None si no hay ninguna."""
        mejor = None
        for evaluacion in self.evaluaciones:
            if mejor is None or evaluacion.nota > mejor.nota:
                mejor = evaluacion
        return mejor

    def promedios(self) -> dict[str, float]:
        """El promedio de cada alumno."""
        notas: dict[str, list[float]] = {}
        for evaluacion in self.evaluaciones:
            if evaluacion.alumno not in notas:
                notas[evaluacion.alumno] = []
            notas[evaluacion.alumno].append(evaluacion.nota)
        return {alumno: sum(suyas) / len(suyas) for alumno, suyas in notas.items()}
