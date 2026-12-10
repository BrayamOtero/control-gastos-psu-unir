import sqlite3
import sys
import threading
from contextlib import closing
from pathlib import Path
from unittest import mock

import pytest
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# app.py ejecuta init_db() al importarse: se evita tocar gastos.db.
_real_connect = sqlite3.connect
with mock.patch("sqlite3.connect", lambda *a, **k: _real_connect(":memory:")):
    import app as app_module


@pytest.fixture(scope="session")
def live_server(tmp_path_factory):
    """Servidor Flask real en un hilo, con una BD SQLite temporal y puerto libre."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(app_module, "DB_PATH", tmp_path_factory.mktemp("db") / "e2e.db")
        app_module.init_db()
        servidor = make_server("127.0.0.1", 0, app_module.app, threaded=True)
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        yield f"http://127.0.0.1:{servidor.server_port}"
        servidor.shutdown()
        hilo.join(timeout=5)


@pytest.fixture(scope="session")
def base_url(live_server):
    """Permite usar rutas relativas en page.goto() y page.request."""
    return live_server


@pytest.fixture(autouse=True)
def bd_limpia(live_server):
    """Cada test parte de una tabla vacía (servidor compartido, datos aislados)."""
    with closing(sqlite3.connect(app_module.DB_PATH)) as conn:
        with conn:
            conn.execute("DELETE FROM gastos")


@pytest.fixture
def crear_gasto(page):
    """Siembra datos vía API (rápido y sin depender de la UI)."""
    def _crear(**cambios):
        payload = {"fecha": "2024-05-10", "importe": "10.00", "categoria": "Ocio",
                   "descripcion": "Gasto de prueba", **cambios}
        respuesta = page.request.post("/gastos", data=payload)
        assert respuesta.status == 201, respuesta.text()
        return respuesta.json()
    return _crear


@pytest.fixture
def filas(page):
    """Filas de datos de la tabla (excluye la fila de cabecera)."""
    return page.get_by_role("row").filter(has=page.get_by_role("cell"))


@pytest.fixture
def fila_de(page):
    """Fila de la tabla que contiene el texto indicado."""
    return lambda texto: page.get_by_role("row").filter(has_text=texto)