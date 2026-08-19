# Deploy local

## Estado atual: execucao nativa

Requisitos: Python compativel, ambiente virtual e, opcionalmente, PostgreSQL, Redis e RabbitMQ. Sem `DATABASE_URL`, o projeto usa SQLite. Com `DEBUG=True`, tasks Celery executam eager por padrao.

```bash
python -m venv .venv
```

Ative o ambiente conforme seu shell e execute:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Valide `http://127.0.0.1:8000/health/` e cadastre a primeira corretora em `/accounts/register/`.

## Variaveis essenciais

Copie os nomes de `.env.example` para um `.env` local e substitua valores de exemplo. O settings suporta:

| Variavel | Uso |
|---|---|
| `DJANGO_ENV`, `DEBUG`, `SECRET_KEY` | Ambiente e seguranca Django |
| `DATABASE_URL` | PostgreSQL; ausente usa SQLite |
| `REDIS_CACHE_URL` | Cache Django |
| `CELERY_BROKER_URL` | RabbitMQ |
| `CELERY_RESULT_BACKEND` | Resultados Celery |
| `OPENAI_API_KEY`, `OPENAI_MODEL` | IA e modelo |
| `MEDIA_ROOT`, `STATIC_ROOT` | Arquivos persistentes e static |

!!! warning "Nome da variavel Redis"
    O settings le `REDIS_CACHE_URL`, enquanto `.env.example` ainda declara `REDIS_URL`. Ate essa divergencia ser corrigida, defina `REDIS_CACHE_URL` explicitamente para configurar o cache.

## Planejado: Docker Compose

A Sprint 19 criara `Dockerfile` e `docker-compose.yml` com Django, PostgreSQL, Redis, RabbitMQ, `celery_worker` e `celery_beat`, healthchecks, volumes e redes. Depois da implementacao, o fluxo esperado sera:

```bash
docker compose config
docker compose build
docker compose up -d
docker compose ps
docker compose logs -f django_app celery_worker
```

Nao use esses comandos no estado atual: os artefatos ainda nao existem.

## Validacao do projeto

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
mkdocs build --strict
```
