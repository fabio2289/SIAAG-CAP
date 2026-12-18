from app import create_app, permissions
from app.activities import routes as activities_routes
from app.assets import routes as assets_routes
from app.classes import routes as classes_routes
from app.inventory import routes as inventory_routes
from app.research import routes as research_routes
from app.reports import routes as reports_routes
from app.veterinary import routes as veterinary_routes


def _cliente_autorizado(monkeypatch):
    app = create_app()
    app.config["TESTING"] = True
    monkeypatch.setattr(
        permissions,
        "verificar_permissao_usuario",
        lambda usuario_id, codigo: True
    )
    cliente = app.test_client()
    with cliente.session_transaction() as sessao:
        sessao["usuario_id"] = 1
        sessao["usuario_nome"] = "Coordenador"
        sessao["funcao_referencia"] = "Coordenador"
    return cliente


def test_pagina_inicial_do_estoque_renderiza(monkeypatch):
    service = inventory_routes.service
    monkeypatch.setattr(service, "listar_produtos", lambda filtros=None, limite=100: [])
    monkeypatch.setattr(service, "contar_produtos", lambda filtros=None: 0)
    monkeypatch.setattr(service, "listar_categorias", lambda: [])
    monkeypatch.setattr(service, "contar_movimentacoes", lambda tipo=None: 0)

    resposta = _cliente_autorizado(monkeypatch).get("/estoque/")
    assert resposta.status_code == 200


def test_pagina_inicial_do_patrimonio_renderiza(monkeypatch):
    monkeypatch.setattr(
        assets_routes.service,
        "listar_patrimonios",
        lambda: []
    )
    resposta = _cliente_autorizado(monkeypatch).get("/patrimonio/")
    assert resposta.status_code == 200


def test_pagina_inicial_de_aulas_renderiza(monkeypatch):
    monkeypatch.setattr(
        classes_routes.service,
        "listar_aulas",
        lambda filtros=None, professor_id=None: []
    )
    monkeypatch.setattr(
        classes_routes.service,
        "listar_professores",
        lambda: []
    )
    resposta = _cliente_autorizado(monkeypatch).get("/aulas-praticas/")
    assert resposta.status_code == 200


def test_pagina_inicial_de_pesquisas_renderiza(monkeypatch):
    monkeypatch.setattr(
        research_routes.service,
        "listar_pesquisas",
        lambda usuario_id, filtros=None: []
    )
    resposta = _cliente_autorizado(monkeypatch).get("/pesquisas/")
    assert resposta.status_code == 200


def test_pagina_inicial_veterinaria_renderiza(monkeypatch):
    monkeypatch.setattr(
        veterinary_routes.service,
        "obter_indicadores",
        lambda: {}
    )
    monkeypatch.setattr(
        veterinary_routes.service,
        "listar_atendimentos",
        lambda filtros=None: []
    )
    resposta = _cliente_autorizado(monkeypatch).get("/veterinaria/")
    assert resposta.status_code == 200


def test_pagina_inicial_de_atividades_renderiza(monkeypatch):
    monkeypatch.setattr(
        activities_routes.service,
        "listar_atividades",
        lambda filtros=None: []
    )
    resposta = _cliente_autorizado(monkeypatch).get("/atividades/")
    assert resposta.status_code == 200


def test_pagina_inicial_de_relatorios_renderiza(monkeypatch):
    resposta = _cliente_autorizado(monkeypatch).get("/relatorios/")
    assert resposta.status_code == 200
