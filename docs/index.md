# Documentacao do SCSI

O **Sistema de Corretora de Seguros Inteligente (SCSI)** e uma aplicacao Django server-rendered para operacao de corretoras, com isolamento logico por tenant, arquivos protegidos, processamento Celery e recursos de IA com LangChain e LangGraph.

Esta documentacao descreve tanto o software implementado quanto os contratos de infraestrutura definidos no PRD. Cada pagina diferencia explicitamente os dois estados:

- **Implementado**: comportamento verificavel no repositorio atual.
- **Planejado**: contrato a ser materializado nas Sprints 19 a 21.
- **Limitacao conhecida**: diferenca relevante entre o PRD e a implementacao.

!!! warning "Infraestrutura em evolucao"
    `Dockerfile`, `docker-compose.yml`, `docker-stack.yml`, entrypoints e scripts de backup/deploy ainda pertencem as proximas sprints. Os guias correspondentes sao especificacoes operacionais e devem ser validados novamente quando esses artefatos forem criados.

## Mapa da documentacao

| Area | Conteudo |
|---|---|
| [Arquitetura](architecture/overview.md) | Componentes, apps, requisicoes e integracoes |
| [Multi-tenant](architecture/multi-tenant.md) | Resolucao, filtros, invariantes e validacao |
| [Dados](architecture/data-model.md) | Entidades e relacionamentos principais |
| [Seguranca](architecture/security.md) | Autorizacao, uploads e downloads protegidos |
| [IA](ai/agents.md) | Agentes, grafos, contexto e fallback |
| [Celery](operations/celery.md) | Tasks, filas e execucao local |
| [Deploy local](deployment/local.md) | Execucao nativa atual e Compose planejado |
| [Deploy Swarm](deployment/production.md) | Topologia, secrets, migracoes e rollout |
| [Backup](deployment/backup.md) | Backup, retencao e restore |
| [Operacao](operations/troubleshooting.md) | Healthchecks e diagnostico |

## Inicio rapido da documentacao

```bash
python -m pip install -r requirements.txt
mkdocs serve
```

Abra `http://127.0.0.1:8000`. Para validar antes de publicar:

```bash
mkdocs build --strict
```

## Fontes de verdade

1. O codigo e as migrations definem o comportamento implementado.
2. `PRD_SCSI.md` define requisitos e arquitetura planejada.
3. `design_system/design-system.html` e os assets associados definem a linguagem visual da aplicacao.
4. Esta documentacao registra a convergencia entre essas fontes; divergencias conhecidas sao mantidas visiveis.
