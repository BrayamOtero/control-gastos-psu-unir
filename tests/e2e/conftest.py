import threading, pytest
from werkzeug.serving import make_server
import app as app_module

@pytest.fixture(scope="session")
def live_server(tmp_path_factory):
    app_module.DB_PATH = tmp_path_factory.mktemp("db") / "e2e.db"
    app_module.init_db()
    server = make_server("127.0.0.1", 5001, app_module.app)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    yield "http://127.0.0.1:5001"
    server.shutdown()