# Healthchecks

## Endpoint atual

`GET /health/` retorna JSON com status `ok`. A rota e publica, dispensada de redirect HTTPS interno e nao consulta banco, Redis, RabbitMQ, storage ou OpenAI.

```bash
curl -i -H 'Host: localhost' http://127.0.0.1:8000/health/
```

Resposta esperada:

```json
{"status": "ok"}
```

Esse endpoint e um **liveness check** do processo Django, nao um readiness check completo.

## Sondagens dos contêineres

| Serviço | Sondagem |
|---|---|
| Django | HTTP 200 em `GET /health/` no loopback |
| PostgreSQL | `pg_isready` pela porta TCP local |
| RabbitMQ | `rabbitmq-diagnostics -q check_port_connectivity` |
| Redis | `redis-cli ping` com resposta `PONG` |
| Celery Worker e Celery Beat | Processo Celery em execução como PID 1 na função esperada |
| Traefik | `traefik healthcheck` no loopback |

No Swarm, a espera de inicialização testa as conexões autenticadas antes de iniciar o processo. As sondagens de liveness usam apenas o próprio serviço. Para verificar prontidão operacional, confira as réplicas, o consumo das filas e a resposta HTTPS conforme o [guia de produção](../deployment/production.md).
