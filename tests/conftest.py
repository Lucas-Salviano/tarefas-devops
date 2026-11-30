"""Preparação dos testes: usa um PostgreSQL descartável, nunca o de produção."""

import os

import pytest

from app import conectar, create_app


@pytest.fixture
def client(monkeypatch):
    url_de_teste = os.environ.get("TEST_DATABASE_URL")
    if not url_de_teste:
        pytest.fail("Defina TEST_DATABASE_URL apontando para um banco de testes.")
    # Trava de segurança: os testes apagam a tabela, então só aceitam banco local.
    if not any(host in url_de_teste for host in ("@localhost", "@127.0.0.1", "@postgres")):
        pytest.fail("TEST_DATABASE_URL precisa ser um banco local ou o da pipeline.")

    monkeypatch.setenv("DATABASE_URL", url_de_teste)
    monkeypatch.delenv("SENTRY_DSN", raising=False)  # testes não enviam erros

    app = create_app()

    # Cada teste começa com a tabela vazia.
    db = conectar()
    with db, db.cursor() as cursor:
        cursor.execute("TRUNCATE tarefas RESTART IDENTITY")
    db.close()

    return app.test_client()
