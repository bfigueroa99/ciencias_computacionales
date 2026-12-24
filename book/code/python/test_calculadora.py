import random

import pytest

from calculadora import calcular, separar


def test_separar():
    assert separar("(12+3)*4") == ["(", "12", "+", "3", ")", "*", "4"]
    assert separar(" 1 2 + 30 ") == ["1", "2", "+", "30"]
    assert separar("") == separar("  ") == []


@pytest.mark.parametrize("cuenta, valor", [
    ("7", 7), ("2 + 3 * 4", 14), ("(2 + 3) * 4", 20), ("10 - 4 - 3", 3), ("10 - (4 - 3)", 9),
    ("8 / 4 / 2", 1), ("2 * 3 + 4", 10), ("((5))", 5), ("007", 7), ("2*(3+4*(5-1))", 38),
])
def test_cuentas(cuenta, valor):
    assert calcular(cuenta) == valor


@pytest.mark.parametrize("cuenta, aviso", [
    ("", "falta un número"), ("2 +", "falta un número"), ("(", "falta un número"), ("(2 + 3", r"falta un \)"),
    ("2 + 3)", r"sobra un \)"), ("2 3", "'3' no va"), ("2 (3)", r"'\(' no va"), ("()", r"'\)' no va"),
    ("* 2", r"'\*' no va"), ("2 + * 3", r"'\*' no va"), ("-2", "'-' no va"), ("2 x 3", "'x' no va"), ("2 ² 3", "'²' no va"),
])
def test_una_cuenta_mal_escrita_dice_que_pasa(cuenta, aviso):
    with pytest.raises(ValueError, match=aviso):
        calcular(cuenta)


def al_azar(azar, hondo):
    if hondo == 0 or azar.random() < 0.2:
        return str(azar.randint(0, 20))
    cuenta = f"{al_azar(azar, hondo - 1)} {azar.choice('+-*/')} {al_azar(azar, hondo - 1)}"
    return f"({cuenta})" if azar.random() < 0.5 else cuenta


def test_contra_python():
    azar = random.Random(100)
    divisiones_por_cero = 0
    for _ in range(2_000):
        cuenta = al_azar(azar, 4)
        try:
            esperado = eval(cuenta)
        except ZeroDivisionError:
            divisiones_por_cero += 1
            with pytest.raises(ZeroDivisionError):
                calcular(cuenta)
        else:
            assert calcular(cuenta) == esperado, cuenta
    assert 0 < divisiones_por_cero < 1_000


def test_muchos_parentesis_no_topan_con_el_limite_de_llamadas():
    assert calcular("(" * 5_000 + "1" + ")" * 5_000) == 1
