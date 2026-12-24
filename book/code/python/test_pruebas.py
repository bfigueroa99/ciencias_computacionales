"""Lo que la sección «Pruebas» dice que pasa: echa a perder la mediana en una copia y corre ahí sus pruebas."""
import os
import subprocess
import sys
from pathlib import Path

import pytest
from mediana import mediana

AQUI = Path(__file__).parent
LIMPIO = {k: v for k, v in os.environ.items() if not k.startswith(("PY", "FORCE_COLOR"))} | {"NO_COLOR": "1"}


@pytest.fixture
def correr(tmp_path):
    (tmp_path / "pytest.ini").write_text("[pytest]\n")  # que no tome la configuración de otra carpeta

    def _correr(viejo, nuevo):
        codigo = (AQUI / "mediana.py").read_text(encoding="utf-8")
        assert codigo.count(viejo) == 1
        (tmp_path / "mediana.py").write_text(codigo.replace(viejo, nuevo), encoding="utf-8")
        (tmp_path / "test_mediana.py").write_bytes((AQUI / "test_mediana.py").read_bytes())
        r = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider"], cwd=tmp_path, env=LIMPIO,
                           capture_output=True, encoding="utf-8", timeout=60)
        fallaron = {l.split("::")[1].split(" ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")}
        return fallaron, r.stdout
    return _correr


def test_sin_ordenar_muestra_los_valores(correr):
    fallaron, salida = correr("sorted(numeros)", "numeros")
    assert "test_cantidad_impar" in fallaron
    assert "assert 1 == 5" in salida and "where 1 = mediana([7, 1, 5])" in salida


def test_ordenar_la_lista_de_quien_llama_solo_lo_nota_una(correr):
    assert correr("orden = sorted(numeros)", "numeros.sort()\n    orden = numeros")[0] == {"test_no_cambia_la_lista"}


def test_cada_caso_de_los_bordes_cuenta_como_una(correr):
    fallaron, salida = correr("return orden[medio]", "return orden[medio] if len(orden) > 1 else 0")
    assert "test_bordes[numeros0-4]" in fallaron and "test_bordes[numeros1-3]" not in fallaron
    assert "collected 8 items" in salida


def test_si_no_lanza_el_error_se_nota(correr):
    assert correr('raise ValueError("no hay números")', "return 0")[0] == {"test_sin_numeros_avisa"}


def test_comparar_float_con_igual():
    assert mediana([0.1, 0.2]) != 0.15
    assert mediana([0.1, 0.2]) == pytest.approx(0.15)


def test_con_O_los_assert_no_se_ejecutan():
    orden = [sys.executable, "-c", "assert False"]
    assert subprocess.run(orden, capture_output=True, env=LIMPIO).returncode == 1
    assert subprocess.run([orden[0], "-O", *orden[1:]], capture_output=True, env=LIMPIO).returncode == 0
