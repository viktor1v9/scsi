# Deploy local

## Execucao nativa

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
| `REDIS_URL` | Cache Django |
| `CELERY_BROKER_URL` | RabbitMQ |
| `CELERY_RESULT_BACKEND` | Resultados Celery |
| `CELERY_TASK_ALWAYS_EAGER` | Execucao sincrona ou via worker |
| `OPENAI_API_KEY`, `OPENAI_MODEL` | IA e modelo |
| `MEDIA_ROOT`, `STATIC_ROOT` | Arquivos persistentes e static |

## Docker Compose

Requisitos: Docker Engine com o plugin Docker Compose. Crie o arquivo de ambiente antes da primeira execucao:

```bash
cp .env.example .env
```

O ambiente local inclui Django, PostgreSQL, Redis, RabbitMQ, `celery_worker` e `celery_beat`. As credenciais e URLs internas de desenvolvimento sao definidas pelo Compose; valores privados da aplicacao continuam no `.env`.

Na primeira execucao, construa a imagem, inicie as dependencias e aplique as migrations antes de subir todos os processos:

```bash
docker compose config --quiet
docker compose build
docker compose up -d postgresql rabbitmq redis
docker compose run --rm django_app python manage.py migrate
docker compose up -d
docker compose ps
```

Valide `http://127.0.0.1:8000/health/`. O painel local do RabbitMQ esta em `http://127.0.0.1:15672/`, com usuario e senha `scsi`.

O Compose desativa o eager mode para que Django envie tasks ao RabbitMQ e o worker consuma as filas `default`, `ai` e `reports`. O volume `media_data` e compartilhado entre Django e o worker para manter anexos e relatorios protegidos acessiveis.

Comandos operacionais:

```bash
docker compose logs -f django_app celery_worker celery_beat
docker compose exec django_app python manage.py check
docker compose exec django_app python manage.py migrate
docker compose down
```

`docker compose down` preserva os volumes. Use `docker compose down --volumes` somente quando quiser apagar definitivamente banco, filas, cache, media, static e estado do beat.

## Validacao do projeto

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
mkdocs build --strict
```
