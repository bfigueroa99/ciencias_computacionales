import pytest
from memoria import capicua_copia, capicua_indices, capicua_recursiva, pico

TODAS = (capicua_copia, capicua_indices, capicua_recursiva)


@pytest.mark.parametrize("capicua", TODAS)
def test_dice_si_se_lee_igual_al_reves(capicua):
    si = ([], [1], [1, 1], [1, 2, 1], [1, 2, 2, 1])
    no = ([1, 2], [1, 2, 3], [1, 2, 3, 1], [1, 2, 3, 4, 1], [1, 2, 1, 1])
    assert [capicua(x) for x in si] == [True] * len(si)
    assert [capicua(x) for x in no] == [False] * len(no)


@pytest.mark.parametrize("capicua", TODAS)
def test_no_toca_la_lista(capicua):
    lista = [1, 2, 3, 2, 1]
    capicua(lista)
    assert lista == [1, 2, 3, 2, 1]


def test_al_duplicar_n_la_memoria_crece_como_dice_el_texto():
    chica, grande = [0] * 800, [0] * 1600
    pico(capicua_recursiva, grande)  # la primera vez Python pide además lo suyo
    veces = {f: pico(f, grande) / max(pico(f, chica), 1) for f in (capicua_copia, capicua_recursiva)}
    assert 1.9 < veces[capicua_copia] < 2.1
    assert 3.5 < veces[capicua_recursiva] < 4.5
    # la de los índices no crece: a lo más un par de números sueltos
    assert pico(capicua_indices, chica) < 500 and pico(capicua_indices, [0] * 100_000) < 500


def test_solo_la_recursiva_tiene_un_tope_de_elementos():
    larga = [0] * 5000
    assert capicua_copia(larga) and capicua_indices(larga)
    with pytest.raises(RecursionError):
        capicua_recursiva(larga)


def test_el_pico_cuenta_lo_que_hay_a_la_vez_y_no_el_total():
    def de_a_una():
        for _ in range(10):
            bytearray(100_000)

    def juntas():
        return [bytearray(100_000) for _ in range(10)]

    assert 100_000 <= pico(de_a_una) < 250_000
    assert 1_000_000 <= pico(juntas) < 1_100_000


def test_si_la_funcion_falla_deja_de_medir():
    import tracemalloc

    with pytest.raises(ZeroDivisionError):
        pico(lambda: 1 / 0)
    assert not tracemalloc.is_tracing()
