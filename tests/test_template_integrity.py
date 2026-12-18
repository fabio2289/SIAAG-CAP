from pathlib import Path

from jinja2 import nodes

from app import create_app


def test_todos_os_templates_compilam_e_referenciam_rotas_e_arquivos_existentes():
    app = create_app()
    referencias_invalidas = []
    arquivos_estaticos_ausentes = []

    with app.app_context():
        nomes = app.jinja_env.list_templates()
        assert nomes, "Nenhum template foi localizado."

        for nome in nomes:
            app.jinja_env.get_template(nome)
            fonte, _, _ = app.jinja_env.loader.get_source(
                app.jinja_env,
                nome
            )
            arvore = app.jinja_env.parse(fonte)

            for chamada in arvore.find_all(nodes.Call):
                if not (
                    isinstance(chamada.node, nodes.Name)
                    and chamada.node.name == "url_for"
                    and chamada.args
                    and isinstance(chamada.args[0], nodes.Const)
                ):
                    continue

                endpoint = chamada.args[0].value
                if endpoint not in app.view_functions:
                    referencias_invalidas.append((nome, endpoint))
                    continue

                if endpoint == "static":
                    for argumento in chamada.kwargs:
                        if (
                            argumento.key == "filename"
                            and isinstance(argumento.value, nodes.Const)
                        ):
                            caminho = Path(app.static_folder) / argumento.value.value
                            if not caminho.is_file():
                                arquivos_estaticos_ausentes.append(
                                    (nome, argumento.value.value)
                                )

    assert not referencias_invalidas, (
        "Templates referenciam endpoints inexistentes: "
        f"{referencias_invalidas}"
    )
    assert not arquivos_estaticos_ausentes, (
        "Templates referenciam arquivos estáticos ausentes: "
        f"{arquivos_estaticos_ausentes}"
    )
