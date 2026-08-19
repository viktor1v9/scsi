# Arquitetura Docker Swarm

Esta pagina define a topologia **planejada** para producao. O arquivo `docker-stack.yml` sera implementado em sprint posterior.

## Redes

```mermaid
flowchart TB
    Internet --> CF[Cloudflare DNS]
    CF --> T[Traefik]
    subgraph traefik_public
      T --> W[django_app]
      T --> DOCS[mkdocs opcional]
    end
    subgraph scsi_v1_internal
      W --> PG[(postgresql)]
      W --> RD[(redis)]
      W --> MQ[(rabbitmq)]
      CW[celery_worker] --> PG
      CW --> RD
      CW --> MQ
      CB[celery_beat] --> PG
      CB --> RD
      CB --> MQ
      CW --> VOL[(media)]
      W --> VOL
    end
    subgraph scsi_v1_egress
      CW --> OPENAI[OpenAI API]
      CB --> OPENAI
    end
```

Somente Traefik publica portas. Django participa de `traefik_public` e `scsi_v1_internal`; PostgreSQL, Redis e RabbitMQ participam apenas da interna. `celery_worker` e `celery_beat` participam de `scsi_v1_internal` e `scsi_v1_egress`, mas nunca de `traefik_public`.

## Servicos esperados

| Servico | Funcao | Exposicao |
|---|---|---|
| `traefik` | Roteamento e TLS wildcard via DNS-01 | 80/443 |
| `django_app` | Aplicacao web | Somente Traefik |
| `celery_worker` | Filas `default`, `ai` e `reports` | Interna e egress |
| `celery_beat` | Agendamento de tasks periodicas | Interna e egress |
| `postgresql` | Dados transacionais | Interna |
| `redis` | Cache e resultados | Interna |
| `rabbitmq` | Broker Celery | Interna |

## Persistencia e secrets

Volumes devem preservar PostgreSQL, media protegida e certificados ACME. Credenciais de banco, `SECRET_KEY`, token Cloudflare e chaves externas devem ser secrets; arquivos de stack nao devem conter valores sensiveis.

## Atualizacao segura

- Fixar imagens por tag imutavel do GHCR.
- Configurar healthcheck, `restart_policy`, limites e reservas.
- Executar migrations uma unica vez sob advisory lock.
- Executar `collectstatic --clear --noinput` apenas no fluxo do app.
- Atualizar servicos com `start-first` quando suportado e rollback automatico em falha.
- Verificar `/health/`, replicas, logs e filas depois do deploy.

Consulte [Deploy de producao](../deployment/production.md) para o runbook.
