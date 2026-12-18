
# Desenvolvido por: Fábio Barbosa

from app import create_app
from app import permissions
from app.users import routes as users_routes


def preparar_cliente(monkeypatch, autorizado=True):
    """Prepara o cliente com usuário autenticado."""

    app = create_app()
    app.config["TESTING"] = True

    monkeypatch.setattr(
        permissions,
        "verificar_permissao_usuario",
        lambda usuario_id, codigo: autorizado
    )

    cliente = app.test_client()

    with cliente.session_transaction() as sessao:
        sessao["usuario_id"] = 1
        sessao["usuario_nome"] = "Coordenador"

    return cliente


def test_consultar_permissoes_usuario(monkeypatch):
    monkeypatch.setattr(
        users_routes,
        "listar_permissoes_usuario",
        lambda usuario_id: ["animais.visualizar"]
    )

    cliente = preparar_cliente(monkeypatch)
    resposta = cliente.get("/usuarios/2/permissoes")

    assert resposta.status_code == 200
    assert resposta.json["permissoes"] == ["animais.visualizar"]


def test_conceder_permissao(monkeypatch):
    monkeypatch.setattr(
        users_routes,
        "conceder_permissao_usuario",
        lambda usuario_id, codigo, concedido_por: True
    )

    cliente = preparar_cliente(monkeypatch)

    resposta = cliente.post(
        "/usuarios/2/permissoes",
        json={"codigo": "animais.visualizar"}
    )

    assert resposta.status_code == 201


def test_revogar_permissao(monkeypatch):
    monkeypatch.setattr(
        users_routes,
        "revogar_permissao_usuario",
        lambda usuario_id, codigo, revogado_por: True
    )

    cliente = preparar_cliente(monkeypatch)

    resposta = cliente.delete(
        "/usuarios/2/permissoes/animais.visualizar"
    )

    assert resposta.status_code == 200


def test_bloquear_usuario_sem_permissao(monkeypatch):
    cliente = preparar_cliente(monkeypatch, autorizado=False)

    resposta = cliente.get("/usuarios/2/permissoes")

    assert resposta.status_code == 403


def test_concessao_sem_codigo(monkeypatch):
    cliente = preparar_cliente(monkeypatch)

    resposta = cliente.post(
        "/usuarios/2/permissoes",
        json={}
    )

    assert resposta.status_code == 400


def test_cadastro_de_usuario(monkeypatch):
    monkeypatch.setattr(users_routes, "validar_usuario", lambda dados: {
        "nome": "Novo usuário", "login": "novo", "funcao_referencia": "Professor"
    })
    monkeypatch.setattr(users_routes, "validar_senha", lambda senha: None)
    monkeypatch.setattr(users_routes, "cadastrar_usuario", lambda *args: 10)
    cliente = preparar_cliente(monkeypatch)
    resposta = cliente.post("/usuarios/novo", data={
        "nome": "Novo usuário", "login": "novo",
        "funcao_referencia": "Professor", "senha": "senha-segura"
    })
    assert resposta.status_code == 302
    assert "/usuarios/painel" in resposta.headers["Location"]


def test_bloqueio_da_propria_conta(monkeypatch):
    cliente = preparar_cliente(monkeypatch)
    resposta = cliente.post("/usuarios/1/status", data={"ativo": "0"})
    assert resposta.status_code == 400


def test_status_de_usuario(monkeypatch):
    monkeypatch.setattr(users_routes, "alterar_status_usuario", lambda *args: True)
    cliente = preparar_cliente(monkeypatch)
    resposta = cliente.post("/usuarios/2/status", data={"ativo": "0"})
    assert resposta.status_code == 200
    assert resposta.json["mensagem"] == "Situação atualizada."


def test_nao_permite_alterar_proprias_permissoes(monkeypatch):
    cliente = preparar_cliente(monkeypatch)
    resposta = cliente.post("/usuarios/1/permissoes", json={"codigo": "animais.visualizar"})
    assert resposta.status_code == 400
