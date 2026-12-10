"""validar(): categoría (partición de equivalencia) y descripción."""
import pytest

BASE = {"fecha": "2024-05-10", "importe": "10"}


@pytest.mark.parametrize(
    "categoria",
    ["Alimentación", "Transporte", "Vivienda", "Servicios", "Salud", "Ocio", "Otros"],
)
def test_cada_categoria_permitida_es_aceptada(app_mod, categoria):
    errores, _, _, categoria_out, _ = app_mod.validar({**BASE, "categoria": categoria})
    assert "categoria" not in errores
    assert categoria_out == categoria


@pytest.mark.parametrize(
    "categoria",
    [
        "Comida",         # inexistente
        "ocio",           # distinta capitalización
        "OCIO",
        "Alimentacion",   # sin tilde
        "Ocio ",          # espacio sobrante
        "",
        None,
        123,
    ],
)
def test_categoria_fuera_del_catalogo_es_rechazada(app_mod, categoria):
    errores, *_ = app_mod.validar({**BASE, "categoria": categoria})
    assert "La categoría debe ser una de" in errores["categoria"]


def test_categoria_ausente_es_rechazada(app_mod):
    errores, *_ = app_mod.validar(dict(BASE))
    assert "categoria" in errores


def test_mensaje_de_categoria_lista_todas_las_opciones_ordenadas(app_mod):
    errores, *_ = app_mod.validar({**BASE, "categoria": "X"})
    esperado = ", ".join(sorted(app_mod.CATEGORIAS))
    assert esperado in errores["categoria"]


@pytest.mark.parametrize(
    "descripcion, esperado",
    [
        ("Cine con amigos", "Cine con amigos"),
        ("", ""),
        ("   ", "   "),         # validar() no recorta; lo hace leer_gasto_valido
        ("ñandú & café ☕", "ñandú & café ☕"),
        ("x" * 1000, "x" * 1000),
    ],
)
def test_descripcion_texto_es_aceptada(app_mod, descripcion, esperado):
    data = {**BASE, "categoria": "Ocio", "descripcion": descripcion}
    errores, *_, descripcion_out = app_mod.validar(data)
    assert "descripcion" not in errores
    assert descripcion_out == esperado


def test_descripcion_ausente_se_normaliza_a_cadena_vacia(app_mod):
    errores, *_, descripcion = app_mod.validar({**BASE, "categoria": "Ocio"})
    assert "descripcion" not in errores
    assert descripcion == ""


def test_descripcion_none_se_normaliza_a_cadena_vacia(app_mod):
    data = {**BASE, "categoria": "Ocio", "descripcion": None}
    errores, *_, descripcion = app_mod.validar(data)
    assert "descripcion" not in errores
    assert descripcion == ""


@pytest.mark.parametrize("descripcion", [123, 1.5, True, ["a"], {"a": 1}])
def test_descripcion_que_no_es_texto_es_rechazada(app_mod, descripcion):
    data = {**BASE, "categoria": "Ocio", "descripcion": descripcion}
    errores, *_ = app_mod.validar(data)
    assert errores["descripcion"] == "La descripción debe ser texto."