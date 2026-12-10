"""Persistencia e integridad de los datos en SQLite."""
import pytest


def contar(db):
    return db.execute("SELECT COUNT(*) FROM gastos").fetchone()[0]


@pytest.mark.parametrize(
    "payload",
    [
        {},                                                                        # campos faltantes
        {"fecha": "2024-02-30", "importe": "-1", "categoria": "X"},                # todo inválido
        ["no", "es", "objeto"],                                                    # cuerpo no objeto
    ],
    ids=["vacio", "campos-invalidos", "cuerpo-no-objeto"],
)
def test_peticion_de_creacion_rechazada_no_escribe_en_la_bd(client, db, payload):
    respuesta = client.post("/gastos", json=payload)

    assert respuesta.status_code == 400
    assert contar(db) == 0


def test_actualizacion_rechazada_deja_el_registro_sin_cambios(client, crear, db):
    gasto = crear(fecha="2024-05-10", importe="10.00", categoria="Ocio", descripcion="Original")

    respuesta = client.put(f"/gastos/{gasto['id']}",
                           json={"fecha": "2024-05-10", "importe": "0", "categoria": "Salud"})

    assert respuesta.status_code == 400
    fila = db.execute("SELECT fecha, importe_centavos, categoria, descripcion FROM gastos").fetchone()
    assert fila == ("2024-05-10", 1000, "Ocio", "Original")


def test_importe_se_almacena_como_entero_en_centavos_sin_error_de_flotantes(client, db):
    client.post("/gastos", json={"fecha": "2024-05-10", "importe": 0.1, "categoria": "Ocio"})
    client.post("/gastos", json={"fecha": "2024-05-10", "importe": "19.99", "categoria": "Ocio"})

    filas = db.execute(
        "SELECT importe_centavos, typeof(importe_centavos) FROM gastos ORDER BY id").fetchall()

    assert filas == [(10, "integer"), (1999, "integer")]


def test_descripcion_omitida_se_guarda_como_cadena_vacia(client, db):
    client.post("/gastos", json={"fecha": "2024-05-10", "importe": "5", "categoria": "Otros"})

    assert db.execute("SELECT descripcion FROM gastos").fetchone() == ("",)


def test_texto_unicode_se_conserva_al_guardar_y_leer(client, crear):
    texto = "Ñandú, café ☕ y 寿司"
    gasto = crear(descripcion=texto)

    assert client.get(f"/gastos/{gasto['id']}").get_json()["descripcion"] == texto


def test_ids_no_se_reutilizan_tras_eliminar(client, crear):
    primero = crear()
    client.delete(f"/gastos/{primero['id']}")

    segundo = crear()

    assert segundo["id"] > primero["id"]


def test_datos_creados_son_visibles_desde_una_conexion_independiente(client, crear, db):
    crear(descripcion="Persistido")

    assert db.execute("SELECT descripcion FROM gastos").fetchall() == [("Persistido",)]