# Cadastro de tarefas — Projeto Final de DevOps

Flask + PostgreSQL (Supabase), Docker, GitHub Actions, Render (Blueprint),
Grafana Cloud (disponibilidade) e Sentry (erros).

Aplicação publicada: https://tarefas-devops-x7xn.onrender.com/

## Rotas

| Método | Rota                     | Função                          |
|--------|--------------------------|---------------------------------|
| GET    | `/`                      | Lista as tarefas                |
| POST   | `/tarefas`               | Cria (rejeita título vazio)     |
| POST   | `/tarefas/<id>/concluir` | Conclui                         |
| POST   | `/tarefas/<id>/excluir`  | Exclui                          |
| GET    | `/erro`                  | Gera exceção para testar Sentry |

## Rodar localmente (PowerShell)

Copie `.env.example` para `.env` e preencha.

```powershell
pip install -r requirements-dev.txt
```

```powershell
flask --app app run
```

## Qualidade

Os testes precisam de um PostgreSQL descartável:

```powershell
docker run -d --name pg-teste -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=tarefas_test -p 5432:5432 postgres:16-alpine
```

```powershell
$env:TEST_DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/tarefas_test"
```

```powershell
ruff check .; ruff format --check .; pytest -v
```

## Deploy

`git push` na branch `main` → pipeline no GitHub Actions (Ruff e Pytest) → se passar,
o Render faz build do Dockerfile e publica (`autoDeployTrigger: checksPass`).
