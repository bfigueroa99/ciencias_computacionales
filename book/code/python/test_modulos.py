"""Pruebas de la sección «Módulos y Paquetes»: arma archivos y los corre en un Python aparte."""
import os
import subprocess
import sys

import pytest


@pytest.fixture
def correr(tmp_path):
    def _correr(archivos, *orden):
        for nombre, texto in archivos.items():
            ruta = tmp_path / nombre
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text(texto, encoding="utf-8")
        r = subprocess.run([sys.executable, *orden], cwd=tmp_path, capture_output=True, text=True, timeout=60,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        return r.stdout.split(), r.stderr
    return _correr


def test_importar_corre_el_archivo_una_sola_vez(correr):
    archivos = {
        "saludo.py": "print('corre', __name__)\n",
        "otro.py": "import saludo\n",
        "main.py": "import saludo\nimport otro\nimport saludo\n",
    }
    assert correr(archivos, "main.py")[0] == ["corre", "saludo"]
    assert correr(archivos, "saludo.py")[0] == ["corre", "__main__"]


def test_from_import_trae_el_valor_de_ese_momento(correr):
    archivos = {
        "caja.py": "total = 0\ndef sumar(n):\n    global total\n    total += n\n",
        "main.py": "import caja\nfrom caja import total\ncaja.sumar(5)\nprint(total, caja.total)\n",
    }
    assert correr(archivos, "main.py")[0] == ["0", "5"]


def test_un_archivo_propio_tapa_al_de_la_biblioteca(correr):
    archivos = {"random.py": "", "main.py": "import random\nprint(random.randint(1, 6))\n"}
    salida, error = correr(archivos, "main.py")
    assert salida == [] and "AttributeError" in error and "randint" in error


def test_un_import_circular_falla_con_from(correr):
    archivos = {
        "a.py": "from b import g\ndef f(): return 1\n",
        "b.py": "from a import f\ndef g(): return 2\n",
        "main.py": "import a\n",
    }
    salida, error = correr(archivos, "main.py")
    assert salida == [] and "ImportError: cannot import name 'f'" in error


def test_un_paquete_y_los_dos_puntos_de_partida(correr):
    archivos = {
        "tienda/__init__.py": "",
        "tienda/precios.py": "IVA = 19\n",
        "tienda/boleta.py": "from .precios import IVA\nprint(IVA, __name__)\n",
        "main.py": "from tienda import boleta\n",
    }
    assert correr(archivos, "main.py")[0] == ["19", "tienda.boleta"]
    assert correr(archivos, "-m", "tienda.boleta")[0] == ["19", "__main__"]
    salida, error = correr(archivos, "tienda/boleta.py")  # corrido suelto no sabe de qué paquete es
    assert salida == [] and "ImportError: attempted relative import" in error


def test_se_busca_primero_junto_al_archivo_que_se_corre(correr, tmp_path):
    archivos = {"sub/main.py": "import sys, vecino\nprint(sys.path[0])\n", "sub/vecino.py": ""}
    salida, _ = correr(archivos, "sub/main.py")  # aunque se corra desde otra carpeta
    assert [os.path.realpath(s) for s in salida] == [os.path.realpath(tmp_path / "sub")]


def test_un_entorno_virtual_tiene_sus_propios_paquetes(tmp_path):
    entorno = tmp_path / ".venv"
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(entorno)], check=True, timeout=60)
    propio = subprocess.run([str(entorno / "bin" / "python"), "-c", "import sys; print(sys.prefix)\nimport pytest"],
                            capture_output=True, text=True, timeout=60)
    assert os.path.realpath(propio.stdout.strip()) == os.path.realpath(entorno)
    assert "ModuleNotFoundError: No module named 'pytest'" in propio.stderr
