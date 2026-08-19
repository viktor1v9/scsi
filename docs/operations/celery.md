# Celery e filas

## Configuracao atual

| Fila | Tasks | Dependencias |
|---|---|---|
| `default` | Notificacoes | RabbitMQ e banco |
| `ai` | Resumos de cliente, proposta, apolice e sinistro | RabbitMQ, banco e OpenAI opcional |
| `reports` | Geracao de PDF/CSV | RabbitMQ, banco e media |

RabbitMQ e o broker; Redis armazena resultados. Payloads usam JSON. A fila `maintenance` prevista no PRD ainda nao foi criada.

```mermaid
flowchart LR
    D[Django] -->|delay| MQ[(RabbitMQ)]
    MQ --> DEF[worker default]
    MQ --> AI[worker ai]
    MQ --> REP[worker reports]
    DEF --> DB[(PostgreSQL)]
    AI --> DB
    REP --> DB
    REP --> M[(Media protegida)]
    DEF --> R[(Redis resultados)]
    AI --> R
    REP --> R
```

## Desenvolvimento

Com `DEBUG=True`, `CELERY_TASK_ALWAYS_EAGER` e `CELERY_TASK_EAGER_PROPAGATES` assumem `True`. Chamadas `.delay()` executam no processo web e propagam erros. Para testar processamento realmente assincrono, configure ambos como falsos, inicie RabbitMQ/Redis e execute:

```bash
celery -A core worker --loglevel=INFO --queues=default,ai,reports
celery -A core inspect ping
celery -A core inspect active_queues
```

## Regras para tasks

- Passe IDs, nao instancias Django.
- Inclua e revalide `brokerage_id`.
- Torne a operacao idempotente ou detecte repeticao.
- Registre falha no objeto de acompanhamento quando aplicavel.
- Nao mantenha transacoes de banco abertas durante chamadas externas longas.
- Separe workloads de IA e relatorios para evitar bloqueio da fila padrao.

## Operacao

Monitore tamanho das filas, tasks ativas, falhas, tempo de execucao e indisponibilidade do broker. O painel em `/celery-panel/` exige a mesma protecao de acesso das demais rotas privadas.
