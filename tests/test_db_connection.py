import pytest

from app import create_app
from app import extensions


class FakeConnection:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def test_get_db_exige_database_url():
    app = create_app()
    app.config["DATABASE_URL"] = None

    with app.app_context():
        with pytest.raises(RuntimeError, match="DATABASE_URL"):
            extensions.get_db()


def test_get_db_reutiliza_conexao_na_requisicao(monkeypatch):
    app = create_app()
    app.config["DATABASE_URL"] = "postgresql://test:test@localhost/test"
    conexao = FakeConnection()
    chamadas = []

    def conectar(*args, **kwargs):
        chamadas.append((args, kwargs))
        return conexao

    monkeypatch.setattr(extensions.psycopg, "connect", conectar)

    with app.app_context():
        primeira = extensions.get_db()
        segunda = extensions.get_db()
        assert primeira is conexao
        assert segunda is conexao
        assert len(chamadas) == 1

    assert conexao.closed is True
