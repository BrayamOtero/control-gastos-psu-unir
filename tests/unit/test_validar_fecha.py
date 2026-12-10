"""validar(): campo fecha. Partición de equivalencia + valores límite."""
import pytest

BASE = {"importe": "10", "categoria": "Ocio"}


def errores_de(app_mod, fecha):
    data = {**BASE}
    if fecha is not ...:
        data["fecha"] = fecha
    return app_mod.validar(data)[0]


@pytest.mark.parametrize(
    "fecha",
    [
        "2024-01-01",  # límite inferior de mes/día
        "2024-12-31",  # límite superior de mes/día
        "2024-02-29",  # año bisiesto
        "2023-02-28",  # último día de febrero no bisiesto
        "2024-04-30",  # mes de 30 días
        "1999-07-15",  # fecha pasada
    ],
)
def test_fecha_valida_no_genera_error(app_mod, fecha):
    # Arrange / Act
    errores, fecha_out, *_ = app_mod.validar({**BASE, "fecha": fecha})
    # Assert
    assert "fecha" not in errores
    assert fecha_out == fecha


@pytest.mark.parametrize(
    "fecha, texto_esperado",
    [
        (..., "obligatoria"),            # ausente
        (None, "obligatoria"),
        ("", "obligatoria"),
        (20240115, "obligatoria"),       # tipo no string
        ("15-01-2024", "AAAA-MM-DD"),    # orden incorrecto
        ("2024/01/15", "AAAA-MM-DD"),    # separador incorrecto
        ("2024-1-5", "AAAA-MM-DD"),      # sin ceros
        ("2024-01-15 ", "AAAA-MM-DD"),   # espacio sobrante
        ("abcd-ef-gh", "AAAA-MM-DD"),
    ],
)
def test_fecha_con_formato_invalido_devuelve_error_de_formato(app_mod, fecha, texto_esperado):
    errores = errores_de(app_mod, fecha)
    assert "fecha" in errores
    assert texto_esperado in errores["fecha"]


@pytest.mark.parametrize(
    "fecha",
    [
        "2024-02-30",  # febrero 30
        "2023-02-29",  # no bisiesto
        "2024-00-10",  # mes 0 (límite inferior -1)
        "2024-13-10",  # mes 13 (límite superior +1)
        "2024-01-00",  # día 0
        "2024-01-32",  # día 32
        "2024-04-31",  # abril tiene 30 días
        "1900-02-29",  # 1900 no es bisiesto
    ],
)
def test_fecha_con_formato_correcto_pero_inexistente_devuelve_error_calendario(app_mod, fecha):
    errores = errores_de(app_mod, fecha)
    assert "calendario" in errores["fecha"]