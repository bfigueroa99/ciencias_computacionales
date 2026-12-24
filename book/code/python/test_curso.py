"""Pruebas de curso.py y de lo que el libro dice de las anotaciones y de @dataclass."""
from dataclasses import FrozenInstanceError, dataclass

import pytest
from curso import Curso, Evaluacion

ANA, BETO, ANA_OTRA = Evaluacion("Ana", 6.5), Evaluacion("Beto", 5.0, "Física"), Evaluacion("Ana", 5.5)


def test_mejor_y_promedios():
    curso = Curso("4A", [BETO, ANA, ANA_OTRA])
    assert curso.mejor() is ANA
    assert curso.promedios() == {"Beto": 5.0, "Ana": 6.0}


def test_un_curso_sin_notas():
    assert Curso("4A").mejor() is None
    assert Curso("4A").promedios() == {}


def test_si_empatan_gana_la_primera():
    assert Curso("4A", [ANA, Evaluacion("Carla", 6.5)]).mejor() is ANA


def test_cada_curso_tiene_su_lista():
    a, b = Curso("4A"), Curso("4B")
    a.evaluaciones.append(ANA)
    assert b.evaluaciones == []


def test_dataclass_escribe_los_metodos_de_siempre():
    assert repr(ANA) == "Evaluacion(alumno='Ana', nota=6.5, ramo='sin ramo')"
    assert ANA == Evaluacion("Ana", 6.5) and ANA != ANA_OTRA


def test_congelada_no_cambia_y_sirve_de_clave():
    with pytest.raises(FrozenInstanceError):
        ANA.nota = 7.0
    assert {ANA: 1}[Evaluacion("Ana", 6.5)] == 1
    with pytest.raises(TypeError):
        hash(Curso("4A"))
    with pytest.raises(TypeError):
        hash(Evaluacion("Ana", [6.5]))  # congelada, pero guarda una lista


def test_una_lista_por_omision_es_un_error_al_definirla():
    with pytest.raises(ValueError):
        @dataclass
        class Mala:
            evaluaciones: list = []


def test_sin_anotacion_no_es_un_dato_del_objeto():
    @dataclass
    class Suelta:
        nombre: str
        evaluaciones = []  # de la clase, y la misma para todos

    a, b = Suelta("a"), Suelta("b")
    a.evaluaciones.append(1)
    assert b.evaluaciones == [1] and repr(b).endswith("Suelta(nombre='b')")


def test_python_no_revisa_las_anotaciones():
    def doble(n: int) -> int:
        return n * 2

    assert doble("ab") == "abab"
    assert Evaluacion("Ana", "seis").nota == "seis"
