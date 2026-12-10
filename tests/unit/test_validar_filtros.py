"""validar_filtros(): mes, categoria y q. 'Hoy' se congela en 2024-06-15."""
import pytest


@pytest.mark.usefixtures("hoy_fijo")
class TestMes:
    @pytest.mark.parametrize(
        "mes",
        [
            "2024-06",   # límite: mes actual
            "2024-05",   # un mes antes del límite
            "2024-01",
            "2023-12",   # año anterior
            "1999-01",
            " 2024-06 ",  # se recorta
        ],
    )
    def test_mes_actual_o_anterior_es_valido(self, app_mod, mes):
        errores, mes_out, *_ = app_mod.validar_filtros({"mes": mes})
        assert errores == {}
        assert mes_out == mes.strip()

    @pytest.mark.parametrize("mes", ["2024-07", "2024-12", "2025-01", "2999-01"])
    def test_mes_posterior_al_actual_es_rechazado(self, app_mod, mes):
        errores, *_ = app_mod.validar_filtros({"mes": mes})
        assert "actual o uno anterior" in errores["mes"]

    @pytest.mark.parametrize(
        "mes",
        ["2024-6", "24-06", "2024/06", "2024-06-15", "abcd-ef", "junio", "2024-006", "2024-"],
    )
    def test_mes_con_formato_incorrecto_es_rechazado(self, app_mod, mes):
        errores, *_ = app_mod.validar_filtros({"mes": mes})
        assert "AAAA-MM" in errores["mes"]

    @pytest.mark.parametrize("mes", ["2024-00", "2024-13", "2024-99"])
    def test_mes_numericamente_fuera_de_rango_es_rechazado(self, app_mod, mes):
        errores, *_ = app_mod.validar_filtros({"mes": mes})
        assert "mes válido" in errores["mes"]

    @pytest.mark.parametrize("args", [{}, {"mes": ""}, {"mes": "   "}])
    def test_mes_ausente_o_vacio_no_genera_error(self, app_mod, args):
        errores, mes, *_ = app_mod.validar_filtros(args)
        assert errores == {}
        assert mes == ""


class TestCategoria:
    @pytest.mark.parametrize(
        "categoria",
        ["Alimentación", "Transporte", "Vivienda", "Servicios", "Salud", "Ocio", "Otros"],
    )
    def test_categoria_permitida_es_valida(self, app_mod, categoria):
        errores, _, categoria_out, _ = app_mod.validar_filtros({"categoria": categoria})
        assert errores == {}
        assert categoria_out == categoria

    @pytest.mark.parametrize("categoria", ["Comida", "ocio", "Alimentacion", "123"])
    def test_categoria_desconocida_es_rechazada(self, app_mod, categoria):
        errores, *_ = app_mod.validar_filtros({"categoria": categoria})
        assert "categoria" in errores
        assert "Ocio" in errores["categoria"]

    @pytest.mark.parametrize("args", [{}, {"categoria": ""}, {"categoria": "  "}])
    def test_categoria_ausente_o_vacia_no_filtra(self, app_mod, args):
        errores, _, categoria, _ = app_mod.validar_filtros(args)
        assert errores == {}
        assert categoria == ""

    def test_categoria_se_recorta_antes_de_validar(self, app_mod):
        errores, _, categoria, _ = app_mod.validar_filtros({"categoria": "  Ocio  "})
        assert errores == {}
        assert categoria == "Ocio"


class TestTextoLibre:
    @pytest.mark.parametrize(
        "q, esperado",
        [("cine", "cine"), ("  cine  ", "cine"), ("", ""), ("   ", ""), ("Ñandú", "Ñandú")],
    )
    def test_q_nunca_genera_error_y_se_recorta(self, app_mod, q, esperado):
        errores, _, _, q_out = app_mod.validar_filtros({"q": q})
        assert errores == {}
        assert q_out == esperado

    def test_q_ausente_devuelve_cadena_vacia(self, app_mod):
        assert app_mod.validar_filtros({})[3] == ""


@pytest.mark.usefixtures("hoy_fijo")
@pytest.mark.parametrize(
    "args, campos_con_error",
    [
        ({"mes": "2024-05", "categoria": "Ocio"}, set()),
        ({"mes": "2024-13", "categoria": "Ocio"}, {"mes"}),
        ({"mes": "2024-05", "categoria": "X"}, {"categoria"}),
        ({"mes": "2030-01", "categoria": "X"}, {"mes", "categoria"}),
        ({}, set()),
    ],
    ids=["ambos-validos", "mes-invalido", "categoria-invalida", "ambos-invalidos", "sin-filtros"],
)
def test_combinacion_de_filtros_reporta_los_errores_esperados(app_mod, args, campos_con_error):
    errores, *_ = app_mod.validar_filtros(args)
    assert set(errores) == campos_con_error