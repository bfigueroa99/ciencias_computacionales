"""Pruebas de book/code/python/funciones.py."""
import pytest
from funciones import anotar, anotar_mal, aplicar, contador, promedio, saludar


def test_por_posicion_por_nombre_y_por_omision():
    assert saludar("Ana") == "Hola, Ana."
    assert saludar("Ana", "Chao") == "Chao, Ana."
    assert saludar(saludo="Chao", nombre="Ana", signo="!") == "Chao, Ana!"


@pytest.mark.parametrize("llamada", [lambda: saludar(), lambda: saludar("Ana", "Chao", "!")], ids=["falta", "sobra"])
def test_argumentos_que_no_calzan(llamada):
    with pytest.raises(TypeError):
        llamada()


def test_la_trampa_de_la_lista_por_omision():
    assert anotar_mal("leer") == ["leer"]
    assert anotar_mal("dormir") == ["leer", "dormir"]


def test_anotar_no_guarda_entre_llamadas_y_usa_la_que_le_dan():
    assert anotar("leer") == ["leer"]
    assert anotar("dormir") == ["dormir"]
    mia = []
    assert anotar("leer", mia) is mia  # una lista vacía también es una lista dada
    assert mia == ["leer"]


def test_promedio():
    assert promedio(4) == 4
    assert promedio(1, 2, 6) == 3
    assert promedio(*[1, 2]) == 1.5
    with pytest.raises(ValueError):
        promedio()


def test_cada_contador_lleva_su_cuenta():
    a, b = contador(), contador()
    assert [a(), a(), a(), b()] == [1, 2, 3, 1]


def test_aplicar():
    assert aplicar(abs, [-1, 2]) == [1, 2]
    assert aplicar(lambda x: x * 2, []) == []


def test_sin_nonlocal_hay_un_error():
    def fuera():
        cuenta = 0

        def dentro():
            cuenta += 1

        dentro()

    with pytest.raises(UnboundLocalError):
        fuera()
