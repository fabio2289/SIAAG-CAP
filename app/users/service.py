"""Serviços de validação e administração de contas do SIAAG.

As dependências do repositório são importadas dentro das operações de banco
para evitar acoplamento circular durante a inicialização da aplicação.
"""

# Desenvolvido por: Fábio Barbosa

def listar_usuarios():
    """Obtém a lista de usuários cadastrados."""
    from app.repositories.user_repository import listar_usuarios as buscar_usuarios
    return buscar_usuarios()


def validar_usuario(dados):
    """Valida e normaliza os dados cadastrais de um usuário."""
    nome = str(dados.get("nome", "")).strip()
    login = str(dados.get("login", "")).strip()
    funcao = str(dados.get("funcao_referencia", "")).strip() or None

    if not nome or not login:
        raise ValueError("Nome e login são obrigatórios.")
    if len(nome) > 150 or len(login) > 100:
        raise ValueError("Nome ou login excede o limite permitido.")
    if funcao and len(funcao) > 100:
        raise ValueError("A função deve ter no máximo 100 caracteres.")

    return {
        "nome": nome,
        "login": login,
        "funcao_referencia": funcao
    }


def validar_senha(senha):
    """Valida os requisitos mínimos da senha administrativa."""
    if not senha or len(senha) < 8:
        return "A senha deve possuir pelo menos 8 caracteres."
    if len(senha) > 128:
        return "A senha deve possuir no máximo 128 caracteres."
    return None


def cadastrar_usuario(dados, senha_hash, operador_id):
    from app.repositories.user_repository import criar_usuario
    return criar_usuario(dados, senha_hash, operador_id)


def editar_usuario(usuario_id, dados, senha_hash, operador_id):
    from app.repositories.user_repository import atualizar_usuario
    return atualizar_usuario(usuario_id, dados, senha_hash, operador_id)


def alterar_status_usuario(usuario_id, ativo, operador_id):
    if not usuario_id or not operador_id:
        return False

    from app.repositories.user_repository import atualizar_status_usuario
    return atualizar_status_usuario(usuario_id, ativo, operador_id)
