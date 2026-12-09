# Arquitetura Docker Swarm

A stack `docker-stack.yml` define a topologia de producao para uma VPS Ubuntu com Docker Swarm.

## Redes

```mermaid
flowchart TB
    Internet --> CF[Cloudflare DNS]
    CF --> T[Traefik]
    subgraph traefik_public
      T --> W[django_app]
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
      EG[Saida para internet]
    end
    W --> EG
    CW --> EG
    CB --> EG
    EG --> OPENAI[OpenAI API]
```

Somente Traefik publica portas. Django participa de `traefik_public` e `scsi_v1_internal` e usa `scsi_v1_egress` para o chat com a OpenAI. PostgreSQL, Redis e RabbitMQ ficam na rede interna. `celery_worker` e `celery_beat` usam a rede interna e `scsi_v1_egress`.

## Servicos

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

Volumes locais preservam PostgreSQL, Redis, RabbitMQ, media protegida, a agenda do Celery Beat e os certificados ACME. Cada réplica web coleta os estáticos no seu próprio filesystem. Django e o worker compartilham `media_data` no mesmo no. Qualquer expansao para multiplos nos precisa manter os servicos com volumes locais junto aos respectivos dados ou adotar armazenamento compartilhado.

A stack monta as credenciais como Docker Secrets. O Traefik recebe o token Cloudflare. Django e o worker recebem a chave da OpenAI para o chat e os resumos, respectivamente.

## Atualizacao segura

O app e os servicos Celery usam a mesma tag versionada do GHCR. A stack define `restart_policy`, limites e reservas para cada servico. Django usa `start-first` com rollback automatico em falha. O Traefik roda em uma unica replica no manager, com verificacao de liveness em loopback e armazenamento ACME persistente. O provedor Swarm do Traefik usa o socket Docker do manager, que concede acesso privilegiado a API do daemon.

O contêiner web aguarda o PostgreSQL e aplica migrations sob advisory lock. O worker e o Beat aguardam também RabbitMQ e Redis. Os [healthchecks dos serviços](../operations/healthchecks.md) verificam liveness independentemente da espera de inicialização.

Consulte [Deploy de producao](../deployment/production.md) para o runbook.
