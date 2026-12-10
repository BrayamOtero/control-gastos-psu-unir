import sqlite3
import sys
from datetime import date
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# app.py ejecuta init_db() al importarse: se redirige a una BD en memoria
# para no tocar gastos.db.
_real_connect = sqlite3.connect
with mock.patch("sqlite3.connect", lambda *a, **k: _real_connect(":memory:")):
    import app as app_module


class _FechaFija(date):
    @classmethod
    def today(cls):
        return date(2024, 6, 15)


@pytest.fixture
def app_mod():
    return app_module


@pytest.fixture
def hoy_fijo(monkeypatch):
    """Congela 'hoy' en 2024-06-15 para los filtros de mes."""
    monkeypatch.setattr(app_module, "date", _FechaFija)
    return _FechaFija.today()


@pytest.fixture
def flask_app():
    return app_module.app