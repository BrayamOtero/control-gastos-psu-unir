"""GET /gastos/resumen: agregación por mes y distribución porcentual."""
import pytest

CATEGORIAS_ORDENADAS = ["Alimentación", "Ocio", "Otros", "Salud", "Servicios", "Transporte", "Vivienda"]


def resumen(client, mes="2024-05"):
    respuesta = client.get("/gastos/resumen", query_string={"mes": mes})
    assert respuesta.status_code == 200
    return respuesta.get_json()


def por_categoria(cuerpo, campo):
    return {c["categoria"]: c[campo] for c in cuerpo["categorias"]}


def test_mes_sin_gastos_devuelve_totales_en_cero_y_mensaje(client):
    cuerpo = resumen(client)

    assert cuerpo["mes"] == "2024-05"
    assert cuerpo["total_centavos"] == 0
    assert cuerpo["mensaje"] == "No hay gastos registrados en este mes"
    assert [c["categoria"] for c in cuerpo["categorias"]] == CATEGORIAS_ORDENADAS
    assert all(c["total_centavos"] == 0 and c["porcentaje"] == 0 for c in cuerpo["categorias"])


def test_resumen_suma_por_categoria_y_calcula_porcentajes(client, crear):
    crear(categoria="Ocio", importe="30.00")
    crear(categoria="Ocio", importe="20.00")      # se acumula con el anterior
    crear(categoria="Transporte", importe="30.00")
    crear(categoria="Salud", importe="20.00")

    cuerpo = resumen(client)

    assert cuerpo["total_centavos"] == 10000
    assert "mensaje" not in cuerpo
    assert por_categoria(cuerpo, "total_centavos") == {
        "Alimentación": 0, "Ocio": 5000, "Otros": 0, "Salud": 2000,
        "Servicios": 0, "Transporte": 3000, "Vivienda": 0}
    assert por_categoria(cuerpo, "porcentaje") == {
        "Alimentación": 0, "Ocio": 50.0, "Otros": 0, "Salud": 20.0,
        "Servicios": 0, "Transporte": 30.0, "Vivienda": 0}


def test_porcentajes_se_redondean_a_dos_decimales(client, crear):
    crear(categoria="Ocio", importe="10.00")
    crear(categoria="Salud", importe="20.00")

    porcentajes = por_categoria(resumen(client), "porcentaje")

    assert porcentajes["Ocio"] == 33.33
    assert porcentajes["Salud"] == 66.67


def test_resumen_incluye_limites_del_mes_y_excluye_meses_vecinos(client, crear):
    crear(fecha="2024-04-30", importe="1.00")     # fuera
    crear(fecha="2024-05-01", importe="10.00")    # dentro (primer día)
    crear(fecha="2024-05-31", importe="5.00")     # dentro (último día)
    crear(fecha="2024-06-01", importe="100.00")   # fuera

    cuerpo = resumen(client)

    assert cuerpo["total_centavos"] == 1500
    assert por_categoria(cuerpo, "porcentaje")["Ocio"] == 100.0


def test_resumen_refleja_modificaciones_y_eliminaciones(client, crear):
    a = crear(categoria="Ocio", importe="40.00")
    b = crear(categoria="Salud", importe="60.00")

    client.put(f"/gastos/{a['id']}", json={"fecha": "2024-06-02", "importe": "40.00",
                                           "categoria": "Ocio"})   # sale de mayo
    despues_de_mover = resumen(client)
    client.delete(f"/gastos/{b['id']}")
    despues_de_borrar = resumen(client)

    assert despues_de_mover["total_centavos"] == 6000
    assert despues_de_borrar["total_centavos"] == 0
    assert "mensaje" in despues_de_borrar


@pytest.mark.parametrize(
    "query, texto",
    [
        ({}, "obligatorio"),
        ({"mes": ""}, "obligatorio"),
        ({"mes": "2024-13"}, "mes válido"),
        ({"mes": "2999-01"}, "actual o uno anterior"),
    ],
    ids=["sin-mes", "mes-vacio", "mes-imposible", "mes-futuro"],
)
def test_resumen_con_mes_invalido_devuelve_400(client, query, texto):
    respuesta = client.get("/gastos/resumen", query_string=query)

    assert respuesta.status_code == 400
    assert texto in respuesta.get_json()["mensajes"]["mes"]