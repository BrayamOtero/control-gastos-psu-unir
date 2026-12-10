"""leer_gasto_valido(): lectura/validación del cuerpo JSON (sin BD)."""
import pytest

VALIDO = {"fecha": "2024-05-10", "importe": "12.50", "categoria": "Ocio", "descripcion": "  Cine  "}


def ejecutar(flask_app, app_mod, **kwargs):
    with flask_app.test_request_context("/gastos", method="POST", **kwargs):
        datos, error = app_mod.leer_gasto_valido()
        if error is not None:
            respuesta, status = error
            return datos, status, respuesta.get_json()
        return datos, None, None


def test_json_valido_devuelve_datos_con_descripcion_recortada(flask_app, app_mod):
    datos, status, cuerpo = ejecutar(flask_app, app_mod, json=VALIDO)
    assert datos == ("2024-05-10", 1250, "Ocio", "Cine")
    assert status is None and cuerpo is None


@pytest.mark.parametrize("payload", [[], [1, 2], "texto", 5, None])
def test_cuerpo_json_que_no_es_objeto_devuelve_400(flask_app, app_mod, payload):
    datos, status, cuerpo = ejecutar(flask_app, app_mod, json=payload)
    assert datos is None
    assert status == 400
    assert "cuerpo" in cuerpo["mensajes"]


def test_cuerpo_sin_json_devuelve_400(flask_app, app_mod):
    datos, status, cuerpo = ejecutar(flask_app, app_mod, data="no es json")
    assert datos is None
    assert status == 400
    assert cuerpo["error"] == "Datos inválidos"


def test_json_malformado_devuelve_400(flask_app, app_mod):
    datos, status, cuerpo = ejecutar(
        flask_app, app_mod, data="{fecha:", content_type="application/json"
    )
    assert datos is None
    assert status == 400


@pytest.mark.parametrize(
    "cambios, campo",
    [
        ({"fecha": "2024-02-30"}, "fecha"),
        ({"importe": "0"}, "importe"),
        ({"categoria": "Nada"}, "categoria"),
        ({"descripcion": 99}, "descripcion"),
    ],
)
def test_campo_invalido_devuelve_400_indicando_el_campo(flask_app, app_mod, cambios, campo):
    datos, status, cuerpo = ejecutar(flask_app, app_mod, json={**VALIDO, **cambios})
    assert datos is None
    assert status == 400
    assert campo in cuerpo["mensajes"]