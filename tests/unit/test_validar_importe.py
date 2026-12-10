"""validar(): campo importe y conversión a centavos."""
from decimal import Decimal

import pytest

BASE = {"fecha": "2024-05-10", "categoria": "Ocio"}


def validar_importe(app_mod, importe):
    return app_mod.validar({**BASE, "importe": importe})


@pytest.mark.parametrize(
    "importe, centavos",
    [
        ("0.01", 1),                 # límite inferior válido
        ("0.1", 10),
        ("1", 100),
        (1, 100),                    # int
        (10.5, 1050),                # float
        ("10.50", 1050),
        ("10.500", 1050),            # ceros extra siguen siendo 2 decimales efectivos
        ("  25  ", 2500),            # espacios se ignoran
        ("99999999.99", 9999999999),  # importe grande
        (Decimal("3.75").__str__(), 375),
    ],
)
def test_importe_valido_se_convierte_a_centavos(app_mod, importe, centavos):
    errores, _, centavos_out, *_ = validar_importe(app_mod, importe)
    assert "importe" not in errores
    assert centavos_out == centavos


@pytest.mark.parametrize(
    "importe, texto_esperado",
    [
        (0, "mayor que cero"),       # límite
        ("0", "mayor que cero"),
        ("0.00", "mayor que cero"),
        (-0.01, "mayor que cero"),   # justo bajo el límite
        (-50, "mayor que cero"),
        ("-1.00", "mayor que cero"),
    ],
)
def test_importe_cero_o_negativo_es_rechazado(app_mod, importe, texto_esperado):
    errores, _, centavos, *_ = validar_importe(app_mod, importe)
    assert texto_esperado in errores["importe"]
    assert centavos is None


@pytest.mark.parametrize(
    "importe",
    ["0.001", "12.345", "1.999", 0.001, 0.1 + 0.2],  # 0.30000000000000004
)
def test_importe_con_mas_de_dos_decimales_es_rechazado(app_mod, importe):
    errores, *_ = validar_importe(app_mod, importe)
    assert "dos decimales" in errores["importe"]


@pytest.mark.parametrize(
    "importe",
    ["abc", "", "   ", "12,50", "1.2.3", "NaN", "Infinity", "-Infinity", "$10"],
)
def test_importe_no_numerico_o_no_finito_es_rechazado(app_mod, importe):
    errores, _, centavos, *_ = validar_importe(app_mod, importe)
    assert "número válido" in errores["importe"]
    assert centavos is None


@pytest.mark.parametrize("importe", [None, True, False, [], {}, (1,)])
def test_importe_ausente_o_de_tipo_incorrecto_es_obligatorio_y_numerico(app_mod, importe):
    errores, *_ = validar_importe(app_mod, importe)
    assert "obligatorio" in errores["importe"]


def test_importe_ausente_en_el_diccionario_genera_error(app_mod):
    errores, *_ = app_mod.validar({**BASE, "categoria": "Ocio"})
    assert "obligatorio" in errores["importe"]