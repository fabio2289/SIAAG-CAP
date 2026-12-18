# Desenvolvido por: Fábio Barbosa

from app import create_app, permissions


def test_dashboard_bloqueia_usuario_sem_login():
    app = create_app()
    app.config["TESTING"] = True

    cliente = app.test_client()
    resposta = cliente.get("/")

    assert resposta.status_code == 302
    assert "/login" in resposta.headers["Location"]


def test_dashboard_bloqueia_usuario_sem_permissao(monkeypatch):
    app = create_app()
    app.config["TESTING"] = True
    monkeypatch.setattr(
        permissions,
        "verificar_permissao_usuario",
        lambda usuario_id, codigo: False
    )

    cliente = app.test_client()
    with cliente.session_transaction() as sessao:
        sessao["usuario_id"] = 1

    resposta = cliente.get("/")
    assert resposta.status_code == 403


def test_dashboard_permite_usuario_com_permissao(monkeypatch):
    app = create_app()
    app.config["TESTING"] = True
    monkeypatch.setattr(
        permissions,
        "verificar_permissao_usuario",
        lambda usuario_id, codigo: codigo == "dashboard.visualizar"
    )

    cliente = app.test_client()
    with cliente.session_transaction() as sessao:
        sessao["usuario_id"] = 1
        sessao["usuario_nome"] = "Usuário de teste"

    resposta = cliente.get("/")
    assert resposta.status_code == 200


def test_logout_encerra_sessao():
    app = create_app()
    app.config["TESTING"] = True

    cliente = app.test_client()
    with cliente.session_transaction() as sessao:
        sessao["usuario_id"] = 1
        sessao["usuario_nome"] = "Usuário de teste"

    resposta = cliente.post("/logout")
    assert resposta.status_code == 302
    assert "/login" in resposta.headers["Location"]

    with cliente.session_transaction() as sessao:
        assert "usuario_id" not in sessao
