import random
import struct
from math import floor, log2

import pytest

from bits import complemento_a_dos, cuantos_unos, desde_base, en_base


@pytest.mark.parametrize("base, formato", [(2, "b"), (8, "o"), (10, "d"), (16, "x")])
def test_en_base_como_las_de_python_y_de_vuelta(base, formato):
    azar = random.Random(99)
    for n in [*range(300), 2**64 - 1, 2**64, *(azar.randrange(10**12) for _ in range(100))]:
        assert en_base(n, base) == format(n, formato)
        assert desde_base(en_base(n, base), base) == n == int(en_base(n, base), base)


def test_lo_que_no_se_puede_escribir_o_leer():
    with pytest.raises(ValueError):
        en_base(-1)
    for base in (-2, 0, 1, 17):
        with pytest.raises(ValueError):
            en_base(5, base)
    with pytest.raises(ValueError):
        cuantos_unos(-1)
    for texto, base in (("", 2), ("102", 2), ("1g", 16), ("-1", 2), ("8", 8)):
        with pytest.raises(ValueError):
            desde_base(texto, base)


def test_cuantos_unos_da_una_vuelta_por_cada_uno():
    class Contado(int):
        restas = 0

        def __sub__(self, otro):
            Contado.restas += 1
            return Contado(int(self) - otro)

        def __and__(self, otro):
            return Contado(int(self) & int(otro))

    for n in range(1_000):
        assert cuantos_unos(n) == bin(n).count("1")
    assert cuantos_unos(Contado(2**100 + 1)) == 2 and Contado.restas == 2


def test_complemento_a_dos_es_lo_que_guarda_la_maquina():
    for n in range(-128, 128):
        assert complemento_a_dos(n) == f"{struct.pack('b', n)[0]:08b}"
    for bits, codigo in ((8, ">b"), (16, ">h"), (32, ">i"), (64, ">q")):
        tope = 2 ** (bits - 1)
        for n in (-tope, -1000 % tope - tope, -5, -1, 0, 5, tope - 1):
            guardado = int.from_bytes(struct.pack(codigo, n), "big")
            assert complemento_a_dos(n, bits) == format(guardado, f"0{bits}b")
            assert (guardado - 2**bits if guardado >= tope else guardado) == n  # cómo se lee
        for n in (-tope - 1, tope):
            with pytest.raises(OverflowError):
                complemento_a_dos(n, bits)


def test_las_cuentas_del_texto():
    assert en_base(13) == "1101" and desde_base("1101") == 13 and 8 + 4 + 1 == 13
    assert all(len(en_base(n)) == floor(log2(n)) + 1 for n in range(1, 5_000))
    assert 0b1101 == 13 and 0xFF == 255 == 0b11111111 and int("1101", 2) == 13 and bin(13) == "0b1101"
    assert (0b1100 & 0b1010, 0b1100 | 0b1010, 0b1100 ^ 0b1010) == (0b1000, 0b1110, 0b0110)
    assert (0b1100 << 1, 0b1100 >> 2) == (0b11000, 0b11)
    assert 12 & 11 == 8
    assert complemento_a_dos(5) == "00000101" and complemento_a_dos(-5) == "11111011"
    assert en_base((0b00000101 + 0b11111011) % 2**8) == "0"
    assert "ñ".encode("utf-8").hex() == "c3b1"


def test_un_decimo_no_termina_en_binario():
    # 0,1 = 0,0(0011): cada cifra sale de duplicar y quedarse con la parte entera
    n, cifras = 1, ""
    for _ in range(13):
        n *= 2
        cifras += str(n // 10)
        n %= 10
    assert cifras == "0001100110011"
    assert 0.5 + 0.25 == 0.75 and 0.1 + 0.2 != 0.3
