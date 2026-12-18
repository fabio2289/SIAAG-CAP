from app import create_app, permissions


def _cliente(monkeypatch, permissoes):
    app = create_app()
    app.config["TESTING"] = True
    monkeypatch.setattr(
        permissions,
        "verificar_permissao_usuario",
        lambda usuario_id, codigo: codigo in permissoes
    )
    cliente = app.test_client()
    with cliente.session_transaction() as sessao:
        sessao["usuario_id"] = 1
        sessao["usuario_nome"] = "Teste"
    return cliente


def test_historico_de_acessos_exige_permissao_de_auditoria(monkeypatch):
    cliente = _cliente(monkeypatch, {"relatorios.visualizar"})
    resposta = cliente.get("/relatorios/historico-acessos")
    assert resposta.status_code == 403


def test_relatorio_veterinario_exige_permissao_de_historico_clinico(monkeypatch):
    cliente = _cliente(monkeypatch, {"relatorios.visualizar"})
    resposta = cliente.get("/relatorios/veterinaria")
    assert resposta.status_code == 403
