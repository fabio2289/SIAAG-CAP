import pytest


@pytest.fixture(autouse=True)
def isolar_consultas_de_usuario_e_permissoes(monkeypatch):
    """Evita que testes de rotas dependam do Supabase real."""

    monkeypatch.setattr(
        "app.permissions.usuario_esta_ativo",
        lambda usuario_id: True
    )
    monkeypatch.setattr(
        "app.repositories.user_repository.usuario_esta_ativo",
        lambda usuario_id: True
    )
    monkeypatch.setattr(
        "app.auth.permission_service.buscar_codigos_por_usuario",
        lambda usuario_id: []
    )
    monkeypatch.setattr(
        "app.permissions.verificar_permissao_usuario",
        lambda usuario_id, codigo: False
    )
