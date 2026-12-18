# Desenvolvido por: Fábio Barbosa

from flask import (
    Blueprint, jsonify, request, session, render_template,
    redirect, url_for, flash
)
from psycopg.errors import UniqueViolation
from werkzeug.security import generate_password_hash

from app.permissions import permission_required
from app.users.service import (
    listar_usuarios, validar_usuario, validar_senha,
    cadastrar_usuario, editar_usuario, alterar_status_usuario
)
from app.repositories.user_repository import buscar_usuario_admin
from app.auth.permission_service import (
    listar_permissoes_usuario,
    conceder_permissao_usuario,
    revogar_permissao_usuario
)


users_bp = Blueprint("users", __name__, url_prefix="/usuarios")


@users_bp.route("/painel", methods=["GET"])
@permission_required("usuarios.visualizar")
def painel():
    return render_template("users/index.html")


@users_bp.route("/", methods=["GET"])
@permission_required("usuarios.visualizar")
def listar():
    return jsonify({"usuarios": listar_usuarios()}), 200


@users_bp.route("/novo", methods=["GET", "POST"])
@permission_required("usuarios.administrar")
def novo():
    if request.method == "POST":
        try:
            dados = validar_usuario(request.form)
        except ValueError as erro_validacao:
            flash(str(erro_validacao), "erro")
            return render_template("users/form.html", usuario=None), 400
        erro = validar_senha(request.form.get("senha", ""))
        if erro:
            flash(erro, "erro")
            return render_template("users/form.html", usuario=None), 400
        try:
            cadastrar_usuario(dados, generate_password_hash(request.form["senha"]), session["usuario_id"])
        except UniqueViolation:
            from app.extensions import get_db
            get_db().rollback()
            flash("Este login já está cadastrado.", "erro")
            return render_template("users/form.html", usuario=None), 409
        flash("Usuário cadastrado. Conceda as permissões necessárias.", "sucesso")
        return redirect(url_for("users.painel"))
    return render_template("users/form.html", usuario=None)


@users_bp.route("/<int:usuario_id>/editar", methods=["GET", "POST"])
@permission_required("usuarios.administrar")
def editar(usuario_id):
    if usuario_id == session.get("usuario_id"):
        flash("Por segurança, não é permitido editar a própria conta por esta tela.", "erro")
        return redirect(url_for("users.painel"))
    usuario = buscar_usuario_admin(usuario_id)
    if not usuario:
        return "Usuário não encontrado.", 404
    if request.method == "POST":
        try:
            dados = validar_usuario(request.form)
        except ValueError as erro_validacao:
            flash(str(erro_validacao), "erro")
            return render_template("users/form.html", usuario=usuario), 400
        senha = request.form.get("senha", "")
        if senha:
            erro = validar_senha(senha)
            if erro:
                flash(erro, "erro")
                return render_template("users/form.html", usuario=usuario), 400
        try:
            atualizado = editar_usuario(
                usuario_id, dados,
                generate_password_hash(senha) if senha else None,
                session["usuario_id"]
            )
            if not atualizado:
                return "Usuário não encontrado.", 404
        except UniqueViolation:
            from app.extensions import get_db
            get_db().rollback()
            flash("Este login já pertence a outro usuário.", "erro")
            return render_template("users/form.html", usuario=usuario), 409
        flash("Dados do usuário atualizados.", "sucesso")
        return redirect(url_for("users.painel"))
    return render_template("users/form.html", usuario=usuario)


@users_bp.route("/<int:usuario_id>/status", methods=["POST"])
@permission_required("usuarios.administrar")
def alterar_status(usuario_id):
    if usuario_id == session.get("usuario_id"):
        return jsonify({"erro": "Não é permitido bloquear a própria conta."}), 400
    ativo = request.form.get("ativo")
    if ativo not in ("0", "1"):
        return jsonify({"erro": "Situação inválida."}), 400
    if not alterar_status_usuario(usuario_id, ativo == "1", session["usuario_id"]):
        flash("Usuário não encontrado.", "erro")
        return redirect(url_for("users.painel"))
    flash("Situação do usuário atualizada.", "sucesso")
    return redirect(url_for("users.painel"))


@users_bp.route("/<int:usuario_id>/permissoes/painel", methods=["GET"])
@permission_required("usuarios.administrar")
def painel_permissoes(usuario_id):
    usuario = buscar_usuario_admin(usuario_id)
    if not usuario:
        return "Usuário não encontrado.", 404
    return render_template("users/permissions.html", usuario_id=usuario_id, usuario=usuario)


@users_bp.route("/<int:usuario_id>/permissoes", methods=["GET"])
@permission_required("usuarios.administrar")
def listar_permissoes(usuario_id):
    return jsonify({"usuario_id": usuario_id, "permissoes": listar_permissoes_usuario(usuario_id)}), 200


@users_bp.route("/<int:usuario_id>/permissoes", methods=["POST"])
@permission_required("usuarios.administrar")
def conceder_permissao(usuario_id):
    dados = request.get_json(silent=True) or {}
    codigo = str(dados.get("codigo", "")).strip()
    if not codigo:
        return jsonify({"erro": "Informe o código da permissão."}), 400
    if usuario_id == session.get("usuario_id"):
        return jsonify({"erro": "Não é permitido alterar as próprias permissões."}), 400
    resultado = conceder_permissao_usuario(usuario_id, codigo, session["usuario_id"])
    if not resultado:
        return jsonify({"erro": "Permissão inválida ou já concedida."}), 400
    return jsonify({"mensagem": "Permissão concedida com sucesso."}), 201


@users_bp.route("/<int:usuario_id>/permissoes/<string:codigo>", methods=["DELETE"])
@permission_required("usuarios.administrar")
def revogar_permissao(usuario_id, codigo):
    if usuario_id == session.get("usuario_id"):
        return jsonify({"erro": "Não é permitido alterar as próprias permissões."}), 400
    resultado = revogar_permissao_usuario(usuario_id, codigo, session["usuario_id"])
    if not resultado:
        return jsonify({"erro": "Permissão não encontrada ou não concedida."}), 404
    return jsonify({"mensagem": "Permissão revogada com sucesso."}), 200
