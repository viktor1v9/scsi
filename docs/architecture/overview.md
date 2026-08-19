# Arquitetura geral

## Componentes

```mermaid
flowchart LR
    U[Usuario] -->|HTTPS / HTML| T[Traefik planejado]
    T --> W[Django web]
    W --> DB[(PostgreSQL)]
    W --> R[(Redis cache/resultados)]
    W --> MQ[(RabbitMQ)]
    W --> M[(Media protegida)]
    W --> O[OpenAI]
    MQ --> C[Celery workers]
    C --> DB
    C --> R
    C --> M
    C --> O
    D[MKDocs] -. documenta .-> W
```

No desenvolvimento sem `DATABASE_URL`, o Django usa SQLite. Traefik e os containers sao componentes planejados; a aplicacao Django, Celery, cache Redis, integracao OpenAI e persistencia de media ja possuem configuracao no codigo.

## Camadas

| Camada | Responsabilidade |
|---|---|
| `core` | Settings, URLs, WSGI/ASGI, Celery, landing e `/health/` |
| `base` | Models abstratos, manager tenant-aware, mixins e admin compartilhado |
| Apps de dominio | Regras de corretora, clientes, seguros, CRM e comissoes |
| `attachments` e `reports` | Arquivos privados e exports PDF/CSV |
| `notifications` | Notificacoes persistidas e polling no navegador |
| `ai_agents` | Resumos, chat, tools, LangChain e LangGraph |
| Templates e `design_system` | Interface server-rendered baseada em Bootstrap/NEXEL |

## Fluxo HTTP atual

```mermaid
sequenceDiagram
    actor User as Usuario
    participant Django
    participant Auth as AuthenticationMiddleware
    participant Tenant as CurrentTenantMiddleware
    participant View
    participant DB as Banco
    User->>Django: Requisicao
    Django->>Auth: Resolve sessao
    Auth->>Tenant: Usuario autenticado
    Tenant->>DB: Primeira membership ativa
    Tenant->>View: current_brokerage/current_membership
    View->>DB: Query filtrada pelo tenant
    DB-->>View: Dados autorizados
    View-->>User: HTML, JSON ou FileResponse
```

Rotas publicas sao liberadas antes da resolucao do tenant. Nas demais rotas, usuarios nao autenticados sao redirecionados para login e usuarios comuns sem membership ativa recebem `403`.

## Apps e dominio

Os apps instalados sao `brokerages`, `accounts`, `clients`, `insurers`, `insurance_lines`, `proposals`, `policies`, `claims`, `attachments`, `crm`, `commissions`, `dashboard`, `reports`, `notifications` e `ai_agents`, alem de `core` e `base`. Consulte [Dominios](../domain/overview.md) para as responsabilidades funcionais.

## Frontend

A interface usa templates Django, Bootstrap, ApexCharts, Feather Icons e JavaScript sem bundler. O shell em `templates/base.html` implementa sidebar, header, breadcrumb, mensagens e polling de notificacoes. O design system usa azul `#3454d1`, texto escuro `#283c50`, estados success/warning/danger e cards densos de CRM; estes mesmos tokens orientam o tema desta documentacao.

## Integracoes e processamento

- Relatorios geram CSV e PDF e sao armazenados como media protegida.
- Tasks de IA e relatorios sao roteadas para filas dedicadas.
- O chat de IA e sincrono; o efeito de digitacao ocorre no navegador depois da resposta completa.
- Sem `OPENAI_API_KEY`, os agentes retornam um fallback local.
- O endpoint `/health/` comprova somente que o processo Django responde.

## Limitacoes conhecidas

- Nao ha API REST publica, OpenAPI, bundler frontend ou testes automatizados.
- Autorizacao granular por role ainda nao esta aplicada de forma uniforme nas views.
- Docker, Swarm, Traefik e scripts operacionais ainda nao existem no repositorio.
- A fila `maintenance` prevista no PRD ainda nao esta configurada.
