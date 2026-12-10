"""validar(): tabla de decisión sobre combinaciones fecha / importe / categoría."""
import pytest

FECHA_OK, FECHA_KO = "2024-05-10", "2024-02-30"
IMPORTE_OK, IMPORTE_KO = "10.00", "-1"
CAT_OK, CAT_KO = "Ocio", "Inexistente"

# fecha, importe, categoría -> campos con error esperados
TABLA = [
    pytest.param(FECHA_OK, IMPORTE_OK, CAT_OK, set(), id="R1-todo-valido"),
    pytest.param(FECHA_KO, IMPORTE_OK, CAT_OK, {"fecha"}, id="R2-solo-fecha-invalida"),
    pytest.param(FECHA_OK, IMPORTE_KO, CAT_OK, {"importe"}, id="R3-solo-importe-invalido"),
    pytest.param(FECHA_OK, IMPORTE_OK, CAT_KO, {"categoria"}, id="R4-solo-categoria-invalida"),
    pytest.param(FECHA_KO, IMPORTE_KO, CAT_OK, {"fecha", "importe"}, id="R5-fecha-e-importe"),
    pytest.param(FECHA_KO, IMPORTE_OK, CAT_KO, {"fecha", "categoria"}, id="R6-fecha-y-categoria"),
    pytest.param(FECHA_OK, IMPORTE_KO, CAT_KO, {"importe", "categoria"}, id="R7-importe-y-categoria"),
    pytest.param(FECHA_KO, IMPORTE_KO, CAT_KO, {"fecha", "importe", "categoria"}, id="R8-todo-invalido"),
]


@pytest.mark.parametrize("fecha, importe, categoria, campos_con_error", TABLA)
def test_combinacion_de_campos_reporta_exactamente_los_errores_esperados(
    app_mod, fecha, importe, categoria, campos_con_error
):
    # Arrange
    data = {"fecha": fecha, "importe": importe, "categoria": categoria}
    # Act
    errores, *_ = app_mod.validar(data)
    # Assert
    assert set(errores) == campos_con_error


def test_diccionario_vacio_reporta_fecha_importe_y_categoria(app_mod):
    errores, *_ = app_mod.validar({})
    assert set(errores) == {"fecha", "importe", "categoria"}


def test_datos_validos_devuelven_tupla_completa_sin_errores(app_mod):
    data = {"fecha": "2024-05-10", "importe": "12.50", "categoria": "Salud", "descripcion": "Dentista"}
    errores, fecha, centavos, categoria, descripcion = app_mod.validar(data)
    assert errores == {}
    assert (fecha, centavos, categoria, descripcion) == ("2024-05-10", 1250, "Salud", "Dentista")