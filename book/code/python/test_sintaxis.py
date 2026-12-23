"""Pruebas del ejemplo de sintaxis básica (capítulo de Python).

Correr desde la raíz del repo:  python3 -m pytest book/code
"""

import subprocess
import sys
from pathlib import Path

import pytest
from sintaxis import clasificar, contar_vocales, suma_de_digitos


@pytest.mark.parametrize(
    "n, esperado", [(-3, "negativo"), (0, "cero"), (1, "positivo"), (10**20, "positivo")]
)
def test_clasificar(n, esperado):
    assert clasificar(n) == esperado


@pytest.mark.parametrize(
    "texto, esperado",
    [("", 0), ("xyz", 0), ("a", 1), ("Árbol", 2), ("murciélago", 5), ("pingüino", 4), ("AGÜERO", 4), ("AEIOU aeiou", 10)],
)
def test_contar_vocales(texto, esperado):
    assert contar_vocales(texto) == esperado


@pytest.mark.parametrize("n", [0, 7, 10, 999, 1234567890, 10**30 + 1])
def test_suma_de_digitos_contra_la_cuenta_con_str(n):
    assert suma_de_digitos(n) == sum(int(d) for d in str(n))


def test_suma_de_digitos_rechaza_negativos():
    with pytest.raises(ValueError):
        suma_de_digitos(-1)


def test_como_programa_imprime_y_como_modulo_no():
    archivo = Path(__file__).with_name("sintaxis.py")
    corrida = subprocess.run(
        [sys.executable, str(archivo)], capture_output=True, text=True, check=True
    )
    assert corrida.stdout.splitlines() == ["0 es cero", "'murciélago' tiene 5 vocales", "1234 suma 10"]
    importado = subprocess.run(
        [sys.executable, "-c", "import sintaxis"],
        capture_output=True, text=True, check=True, cwd=archivo.parent,
    )
    assert importado.stdout == ""
