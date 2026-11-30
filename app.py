"""Cadastro de tarefas: Flask + PostgreSQL + Sentry."""

import json
import os

import psycopg2
import sentry_sdk
from flask import Flask, abort, g, redirect, render_template, request, url_for
from psycopg2.extras import RealDictCursor
from sentry_sdk.integrations.flask import FlaskIntegration

TAMANHO_MAXIMO_TITULO = 200


def validar_titulo(titulo):
    """Regra de negócio: devolve (título limpo, mensagem de erro ou None)."""
    titulo = (titulo or "").strip()
    if not titulo:
        return titulo, "O título não pode ficar vazio."
    if len(titulo) > TAMANHO_MAXIMO_TITULO:
        return titulo, f"O título deve ter no máximo {TAMANHO_MAXIMO_TITULO} caracteres."
    return titulo, None


def conectar():
    """Abre uma conexão usando a variável de ambiente DATABASE_URL."""
    return psycopg2.connect(os.environ["DATABASE_URL"], cursor_factory=RealDictCursor)


def get_db():
    """Reaproveita a mesma conexão durante um request."""
    if "db" not in g:
        g.db = conectar()
    return g.db


def executar(sql, parametros=()):
    """Executa um comando SQL em uma transação (commit ou rollback automático)."""
    db = get_db()
    with db, db.cursor() as cursor:
        cursor.execute(sql, parametros)
        if cursor.description:  # SELECT: devolve as linhas
            return cursor.fetchall()
        return cursor.rowcount  # INSERT/UPDATE/DELETE: linhas afetadas


def criar_tabelas():
    executar(
        """
        CREATE TABLE IF NOT EXISTS tarefas (
            id SERIAL PRIMARY KEY,
            titulo VARCHAR(200) NOT NULL,
            concluida BOOLEAN NOT NULL DEFAULT FALSE
        )
        """
    )
    # No Supabase, bloqueia o acesso à tabela pela API pública.
    # A aplicação é dona da tabela e continua acessando normalmente.
    executar("ALTER TABLE tarefas ENABLE ROW LEVEL SECURITY")


def iniciar_sentry():
    """Liga o Sentry somente quando SENTRY_DSN estiver configurado."""
    dsn = os.environ.get("SENTRY_DSN")
    if dsn:
        sentry_sdk.init(dsn=dsn, integrations=[FlaskIntegration()])


def create_app():
    iniciar_sentry()
    app = Flask(__name__)

    @app.teardown_appcontext
    def fechar_conexao(_erro):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def pagina(erro=None, status=200):
        tarefas = executar("SELECT id, titulo, concluida FROM tarefas ORDER BY id")
        return render_template("index.html", tarefas=tarefas, erro=erro), status

    @app.get("/")
    def listar():
        return pagina()

    @app.post("/tarefas")
    def criar():
        titulo, erro = validar_titulo(request.form.get("titulo"))
        if erro:
            return pagina(erro, 400)
        executar("INSERT INTO tarefas (titulo) VALUES (%s)", (titulo,))
        return redirect(url_for("listar"))

    @app.post("/tarefas/<int:tarefa_id>/concluir")
    def concluir(tarefa_id):
        if not executar("UPDATE tarefas SET concluida = TRUE WHERE id = %s", (tarefa_id,)):
            abort(404)
        return redirect(url_for("listar"))

    @app.post("/tarefas/<int:tarefa_id>/excluir")
    def excluir(tarefa_id):
        if not executar("DELETE FROM tarefas WHERE id = %s", (tarefa_id,)):
            abort(404)
        return redirect(url_for("listar"))

    @app.get("/erro")
    def erro_proposital():
        raise RuntimeError("Erro proposital para testar o Sentry")

    with app.app_context():
        criar_tabelas()

    return app
