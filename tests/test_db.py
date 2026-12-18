"""Testes de configuração do acesso PostgreSQL do SIAAG."""

from config import Config


def test_config_expoe_database_url_postgresql():
    assert hasattr(Config, "DATABASE_URL")
    assert not hasattr(Config, "MYSQL_HOST")
