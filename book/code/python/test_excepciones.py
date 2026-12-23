"""Pruebas de book/code/python/excepciones.py: errores, y qué corre en cada caso."""
import pytest
from excepciones import NotaInvalida, Seguimiento, anotar_pasos, leer_nota, leer_notas, promedio_del_archivo


@pytest.mark.parametrize("texto, nota", [("1.0", 1.0), ("7", 7.0), (" 5.5\n", 5.5)])
def test_una_nota_valida(texto, nota):
    assert leer_nota(texto) == nota


@pytest.mark.parametrize("texto, motivo", [
    ("siete", "no es un número: 'siete'"), ("", "no es un número: ''"), ("5,5", "no es un número: '5,5'"),
    ("0.9", "fuera de escala: 0.9"), ("7.1", "fuera de escala: 7.1"), ("nan", "fuera de escala: nan"),
])
def test_una_nota_invalida(texto, motivo):
    with pytest.raises(NotaInvalida) as e:
        leer_nota(texto)
    assert str(e.value) == motivo


def test_from_guarda_el_error_original():
    with pytest.raises(NotaInvalida) as e:
        leer_nota("siete")
    assert type(e.value.__cause__) is ValueError


def test_quien_atrapa_value_error_tambien_atrapa_el_propio():
    with pytest.raises(ValueError):
        leer_nota("8")


def _archivo(tmp_path, texto):
    ruta = tmp_path / "notas.txt"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def test_el_promedio(tmp_path):
    assert promedio_del_archivo(_archivo(tmp_path, "4.0\n6.0\n")) == 5.0


def test_sin_archivo_o_vacio_es_none(tmp_path):
    assert promedio_del_archivo(tmp_path / "no-esta.txt") is None
    assert promedio_del_archivo(_archivo(tmp_path, "")) is None


def test_una_nota_invalida_no_se_esconde(tmp_path):
    with pytest.raises(NotaInvalida, match="siete"):
        promedio_del_archivo(_archivo(tmp_path, "4.0\nsiete\n"))


def test_with_cierra_el_archivo_aunque_haya_un_error(tmp_path, monkeypatch):
    abiertos = []

    def espia(*args, **kwargs):
        abiertos.append(open(*args, **kwargs))
        return abiertos[-1]

    monkeypatch.setattr("excepciones.open", espia, raising=False)
    with pytest.raises(NotaInvalida):
        leer_notas(_archivo(tmp_path, "x\n"))
    assert [a.closed for a in abiertos] == [True]


def test_el_orden_de_los_bloques():
    bien, mal, otro = [], [], []
    anotar_pasos("5.0", bien)
    anotar_pasos("x", mal)
    assert (bien, mal) == (["try", "else", "finally"], ["try", "except", "finally"])
    with pytest.raises(TypeError):  # no es una NotaInvalida: nadie la atrapa, y finally corre igual
        anotar_pasos(None, otro)
    assert otro == ["try", "finally"]


def test_un_error_que_no_se_esperaba_sigue_su_camino(tmp_path):
    with pytest.raises(OSError):
        promedio_del_archivo(tmp_path)  # existe, pero es una carpeta


def test_una_linea_en_blanco_no_es_una_nota(tmp_path):
    with pytest.raises(NotaInvalida, match="no es un número: ''"):
        promedio_del_archivo(_archivo(tmp_path, "4.0\n\n"))


def test_un_contexto_sale_siempre_y_no_traga_el_error():
    s = Seguimiento()
    with s as el_mismo:
        assert el_mismo is s and s.pasos == ["entra"]
    assert s.pasos == ["entra", "sale"]
    with pytest.raises(NotaInvalida):
        with s:
            leer_nota("9")
    assert s.pasos == ["entra", "sale", "entra", "sale por NotaInvalida"]
