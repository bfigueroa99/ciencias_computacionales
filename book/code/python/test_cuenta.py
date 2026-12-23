"""Pruebas de book/code/python/cuenta.py: lo que el libro dice de clases y objetos."""
import pytest
from cuenta import Cuenta, CuentaConCredito


def test_cada_objeto_tiene_sus_atributos():
    ana, beto = Cuenta("Ana", 1000), Cuenta("Beto")
    ana.depositar(500)
    assert (ana.saldo, beto.saldo) == (1500, 0)
    ana.girar(1500)  # justo lo que hay
    assert ana.saldo == 0
    ana.depositar(1)  # el menor monto que sirve
    ana.girar(1)
    assert ana.saldo == 0


def test_un_metodo_es_una_funcion_con_el_objeto_como_primer_argumento():
    ana = Cuenta("Ana", 1000)
    Cuenta.depositar(ana, 500)
    assert ana.saldo == 1500


@pytest.mark.parametrize("operacion", ["depositar", "girar"])
@pytest.mark.parametrize("monto", [0, -1])
def test_un_monto_que_no_es_positivo_no_cambia_nada(operacion, monto):
    ana = Cuenta("Ana", 1000)
    with pytest.raises(ValueError, match="positivo"):
        getattr(ana, operacion)(monto)
    assert ana.saldo == 1000


def test_girar_de_mas_no_cambia_nada():
    ana = Cuenta("Ana", 1000)
    with pytest.raises(ValueError, match="no alcanza"):
        ana.girar(1001)
    assert ana.saldo == 1000


def test_como_se_muestra():
    assert repr(Cuenta("Ana", 1000)) == str(Cuenta("Ana", 1000)) == "Cuenta('Ana', 1000)"
    assert f"{[Cuenta('Ana')]}" == "[Cuenta('Ana', 0)]"


def test_iguales_no_es_el_mismo():
    a, b = Cuenta("Ana", 1000), Cuenta("Ana", 1000)
    assert a == b and a is not b
    assert a != Cuenta("Ana", 999) and a != Cuenta("Beto", 1000)
    assert a != ("Ana", 1000) and a != None  # noqa: E711


def test_con_eq_propio_ya_no_es_hashable():
    with pytest.raises(TypeError, match="unhashable"):
        {Cuenta("Ana")}


def test_el_credito_cuenta_al_comparar_y_al_mostrar():
    c = CuentaConCredito("Ana", 1000, 200)
    assert c == CuentaConCredito("Ana", 1000, 200)
    assert c != CuentaConCredito("Ana", 1000)
    assert c != Cuenta("Ana", 1000) and Cuenta("Ana", 1000) != c
    assert repr(c) == "CuentaConCredito('Ana', 1000, 200)"
    assert repr(CuentaConCredito("Ana")) == "CuentaConCredito('Ana', 0, 0)"


def test_solo_son_iguales_las_de_la_misma_clase():
    class Otra(Cuenta):
        pass

    assert Otra("Ana", 1) == Otra("Ana", 1)
    assert Otra("Ana", 1) != Cuenta("Ana", 1)


def test_eq_le_deja_la_respuesta_al_otro_si_no_sabe():
    class IgualATodo:
        def __eq__(self, otra):
            return True

    assert Cuenta("Ana") == IgualATodo()


def test_la_subclase_hereda_y_cambia_solo_lo_disponible():
    c = CuentaConCredito("Ana", 1000, credito=500)
    assert isinstance(c, Cuenta) and c.disponible() == 1500
    c.girar(1500)
    assert c.saldo == -500
    with pytest.raises(ValueError, match="no alcanza"):
        c.girar(1)
    c.depositar(600)
    assert c.saldo == 100
