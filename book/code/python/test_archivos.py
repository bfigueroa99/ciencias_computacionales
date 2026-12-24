import json
from pathlib import Path

import pytest

import archivos
from archivos import anotar, buscar, cargar, guardar


def test_anotar_crea_el_archivo_y_despues_agrega_al_final(tmp_path):
    ruta = tmp_path / "diario.txt"
    anotar(ruta, "comprar piñones")
    anotar(ruta, "estudiar")
    assert ruta.read_bytes() == "comprar piñones\nestudiar\n".encode("utf-8")


def test_buscar_da_el_numero_y_la_linea_sin_su_salto(tmp_path):
    ruta = tmp_path / "diario.txt"
    ruta.write_text("uno \n\ndos uno\ntres\nuno", encoding="utf-8")  # la última, sin salto
    assert buscar(ruta, "uno") == [(1, "uno "), (3, "dos uno"), (5, "uno")]
    assert buscar(ruta, "cuatro") == []
    ruta.write_text("", encoding="utf-8")
    assert buscar(ruta, "uno") == []


@pytest.mark.parametrize("datos", [
    {}, [], None, 7, "ñandú", {"Ana": [6.5, 7.0], "Beto": []}, [{"activo": True, "nota": None}],
])
def test_lo_que_se_guarda_vuelve_igual(tmp_path, datos):
    ruta = tmp_path / "datos.json"
    guardar(ruta, datos)
    assert cargar(ruta, si_no_existe="no está") == datos
    assert [p.name for p in tmp_path.iterdir()] == ["datos.json"]


def test_guardar_se_puede_leer_a_ojo(tmp_path):
    guardar(tmp_path / "a.json", {"Muñoz": 6.5})
    assert (tmp_path / "a.json").read_text(encoding="utf-8") == '{\n  "Muñoz": 6.5\n}'


def test_cargar_lo_que_no_existe(tmp_path):
    assert cargar(tmp_path / "nada.json") is None
    assert cargar(tmp_path / "nada.json", si_no_existe={}) == {}


def test_un_archivo_danado_no_pasa_por_vacio(tmp_path):
    ruta = tmp_path / "a.json"
    ruta.write_text('{"Ana": [6.5,', encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        cargar(ruta, si_no_existe={})


def test_si_guardar_falla_queda_lo_que_habia(tmp_path, monkeypatch):
    ruta = tmp_path / "a.json"
    guardar(ruta, {"Ana": 6.5})
    with pytest.raises(TypeError):
        guardar(ruta, {"Ana": {1, 2}})  # JSON no tiene conjuntos
    assert cargar(ruta) == {"Ana": 6.5}

    def se_cae(self, texto, encoding):
        with open(self, "w", encoding=encoding) as archivo:
            archivo.write(texto[:3])
        raise OSError("disco lleno")

    monkeypatch.setattr(archivos.Path, "write_text", se_cae)
    with pytest.raises(OSError):
        guardar(ruta, {"Ana": 7.0})
    assert cargar(ruta) == {"Ana": 6.5}


def test_lo_que_el_texto_dice_de_open(tmp_path):
    ruta = tmp_path / "a.txt"
    ruta.write_text("viejo", encoding="utf-8")
    with open(ruta, "w", encoding="utf-8"):
        assert ruta.read_text(encoding="utf-8") == ""  # se borra al abrirlo
    with pytest.raises(FileExistsError):
        open(ruta, "x", encoding="utf-8")
    with pytest.raises(FileNotFoundError):
        open(tmp_path / "b.txt", encoding="utf-8")
    assert "ñ".encode("utf-8") == b"\xc3\xb1" and "ñ".encode("utf-8").decode("cp1252") == "Ã±"


def test_lo_que_el_texto_dice_de_json():
    assert json.loads(json.dumps({"a": (1, 2)})) == {"a": [1, 2]}
    assert json.loads(json.dumps({7: "a"})) == {"7": "a"}
    assert json.dumps([True, None, 1.5]) == "[true, null, 1.5]"
    assert json.dumps("ñ") == r'"\u00f1"'
    assert issubclass(json.JSONDecodeError, ValueError)
    for texto in ("{'a': 1}", '{"a": 1,}', '{"a": 1} // nota'):
        with pytest.raises(json.JSONDecodeError):
            json.loads(texto)
