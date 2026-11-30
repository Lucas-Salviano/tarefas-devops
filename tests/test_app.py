from app import TAMANHO_MAXIMO_TITULO, conectar, validar_titulo


def buscar_tarefas():
    """Consulta direto no banco, para confirmar o que foi gravado."""
    db = conectar()
    with db, db.cursor() as cursor:
        cursor.execute("SELECT id, titulo, concluida FROM tarefas ORDER BY id")
        tarefas = cursor.fetchall()
    db.close()
    return tarefas


# Regras de negócio


def test_titulo_valido_tem_espacos_removidos():
    assert validar_titulo("  Estudar  ") == ("Estudar", None)


def test_titulo_vazio_e_invalido():
    for titulo in ("", "   ", None):
        _, erro = validar_titulo(titulo)
        assert erro == "O título não pode ficar vazio."


def test_titulo_longo_demais_e_invalido():
    _, erro = validar_titulo("a" * (TAMANHO_MAXIMO_TITULO + 1))
    assert erro is not None


# Rotas, cadastro e consulta


def test_pagina_inicial_responde_200(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "Nenhuma tarefa cadastrada" in resposta.get_data(as_text=True)


def test_criar_grava_no_banco_e_aparece_na_lista(client):
    resposta = client.post("/tarefas", data={"titulo": "Estudar DevOps"}, follow_redirects=True)

    assert resposta.status_code == 200
    assert "Estudar DevOps" in resposta.get_data(as_text=True)
    assert buscar_tarefas() == [{"id": 1, "titulo": "Estudar DevOps", "concluida": False}]


def test_criar_com_titulo_vazio_e_rejeitado(client):
    resposta = client.post("/tarefas", data={"titulo": "   "})

    assert resposta.status_code == 200  # erro proposital
    assert "não pode ficar vazio" in resposta.get_data(as_text=True)
    assert buscar_tarefas() == []


def test_concluir_tarefa(client):
    client.post("/tarefas", data={"titulo": "Entregar projeto"})

    resposta = client.post("/tarefas/1/concluir")

    assert resposta.status_code == 302
    assert buscar_tarefas()[0]["concluida"] is True


def test_excluir_tarefa(client):
    client.post("/tarefas", data={"titulo": "Apagar depois"})

    resposta = client.post("/tarefas/1/excluir")

    assert resposta.status_code == 302
    assert buscar_tarefas() == []


def test_tarefa_inexistente_responde_404(client):
    assert client.post("/tarefas/999/concluir").status_code == 404
    assert client.post("/tarefas/999/excluir").status_code == 404


def test_rota_erro_gera_erro_500(client):
    assert client.get("/erro").status_code == 500
