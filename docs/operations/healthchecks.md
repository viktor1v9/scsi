# Healthchecks

## Endpoint atual

`GET /health/` retorna JSON com status `ok`. A rota e publica, dispensada de redirect HTTPS interno e nao consulta banco, Redis, RabbitMQ, storage ou OpenAI.

```bash
curl -i http://127.0.0.1:8000/health/
```

Resposta esperada:

```json
{"status": "ok"}
```

Esse endpoint e um **liveness check** do processo Django, nao um readiness check completo.

## Verificacoes por componente

| Componente | Verificacao |
|---|---|
| Django | `/health/`, logs e replica ativa |
| PostgreSQL | Conexao autenticada e query simples |
| RabbitMQ | Conexao do worker e tamanho das filas |
| Redis | Ping e leitura/escrita controlada |
| Celery | `celery -A core inspect ping` e filas ativas |
| Media | Escrita/leitura em volume de teste sem exposicao publica |
| Traefik | Router, certificado e resposta HTTPS |

Dependencias nao devem ser adicionadas indiscriminadamente ao liveness, pois uma falha externa causaria reinicios em cascata. Use checks separados para readiness e monitoramento.
