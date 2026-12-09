# tests/conftest.py
import sys, pytest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app as app_module

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "DB_PATH", tmp_path / "test.db")
    app_module.init_db()              # crea la tabla en la BD temporal
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c