"""GET /gastos: ordenamiento y combinación de filtros contra SQLite."""
import pytest


@pytest.fixture
def datos(crear):
    """IDs 1..4 (el orden de creación es relevante para los desempates)."""
    crear(fecha="2024-05-10", importe="10.00", categoria="Ocio", descripcion="Cine con amigos")   # 1
    crear(fecha="2024-05-10", importe="5.00", categoria="Transporte", descripcion="Bus")          # 2
    crear(fecha="2024-04-30", importe="20.00", categoria="Ocio", descripcion="CINE abril")        # 3
    crear(fecha="2024-05-01", importe="30.00", categoria="Alimentación", descripcion="Café y pan")  # 4


def ids(client, **params):
    respuesta = client.get("/gastos", query_string=params)
    assert respuesta.status_code == 200
    return [g["id"] for g in respuesta.get_json()]


def test_listado_sin_gastos_devuelve_lista_vacia(client):
    respuesta = client.get("/gastos")

    assert respuesta.status_code == 200
    assert respuesta.get_json() == []


def test_listado_ordena_por_fecha_desc_y_desempata_por_id_desc(client, datos):
    assert ids(client) == [2, 1, 4, 3]


def test_listado_expone_importe_en_unidades_y_campos_completos(client, datos):
    primero = client.get("/gastos").get_json()[1]  # id 1

    assert primero == {"id": 1, "fecha": "2024-05-10", "importe": 10.0,
                       "categoria": "Ocio", "descripcion": "Cine con amigos"}


@pytest.mark.parametrize(
    "filtros, esperado",
    [
        ({"mes": "2024-05"}, [2, 1, 4]),
        ({"mes": "2024-04"}, [3]),                                       # límite de mes
        ({"categoria": "Ocio"}, [1, 3]),
        ({"q": "cine"}, [1, 3]),                                          # sin distinguir mayúsculas
        ({"q": "CAFÉ"}, [4]),                                             # casefold con tilde
        ({"q": "  bus  "}, [2]),                                          # se recorta
        ({"mes": "2024-05", "categoria": "Ocio"}, [1]),
        ({"mes": "2024-04", "q": "cine"}, [3]),
        ({"categoria": "Transporte", "q": "cine"}, []),                   # sin coincidencias
        ({"mes": "2024-05", "categoria": "Ocio", "q": "cine"}, [1]),      # los tres filtros
        ({"mes": "2023-01"}, []),                                         # mes sin datos
        ({"mes": "", "categoria": "", "q": ""}, [2, 1, 4, 3]),            # vacíos = sin filtro
    ],
    ids=["mes", "mes-limite", "categoria", "q-case", "q-casefold", "q-recorta", "mes+cat",
         "mes+q", "cat+q-vacio", "mes+cat+q", "mes-sin-datos", "filtros-vacios"],
)
def test_filtros_individuales_y_combinados_devuelven_los_gastos_esperados(client, datos, filtros, esperado):
    assert ids(client, **filtros) == esperado


@pytest.mark.parametrize("q", ["%", "_", "'; DROP TABLE gastos; --"])
def test_texto_de_busqueda_se_trata_como_literal_y_no_como_sql(client, datos, db, q):
    assert ids(client, q=q) == []
    assert db.execute("SELECT COUNT(*) FROM gastos").fetchone()[0] == 4


@pytest.mark.parametrize(
    "filtros, campos_con_error",
    [
        ({"mes": "2999-01"}, {"mes"}),
        ({"categoria": "Inexistente"}, {"categoria"}),
        ({"mes": "2024-13", "categoria": "Inexistente"}, {"mes", "categoria"}),
    ],
)
def test_filtros_invalidos_devuelven_400_y_no_consultan_datos(client, datos, filtros, campos_con_error):
    respuesta = client.get("/gastos", query_string=filtros)

    assert respuesta.status_code == 400
    assert set(respuesta.get_json()["mensajes"]) == campos_con_error