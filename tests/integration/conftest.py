import sqlite3
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# app.py ejecuta init_db() al importarse: se evita tocar gastos.db.
_real_connect = sqlite3.connect
with mock.patch("sqlite3.connect", lambda *a, **k: _real_connect(":memory:")):
    import app as app_module


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Test client con una BD SQLite nueva y vacía por cada test."""
    monkeypatch.setattr(app_module, "DB_PATH", tmp_path / "test.db")
    app_module.init_db()
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


@pytest.fixture
def db(client):
    """Conexión independiente a la misma BD, para verificar el estado real."""
    conn = sqlite3.connect(app_module.DB_PATH)
    yield conn
    conn.close()


@pytest.fixture
def crear(client):
    """Fábrica: crea un gasto vía API (valores por defecto válidos) y devuelve su JSON."""
    def _crear(**cambios):
        payload = {
            "fecha": "2024-05-10",
            "importe": "10.00",
            "categoria": "Ocio",
            "descripcion": "Gasto de prueba",
            **cambios,
        }
        respuesta = client.post("/gastos", json=payload)
        assert respuesta.status_code == 201, respuesta.get_json()
        return respuesta.get_json()
    return _crear