# PRD_SCSI — Sistema de Gestão para Corretora de Seguros Inteligente

Documento oficial de Produto, Arquitetura e Implementação do **SCSI — Sistema de Gestão para Corretora de Seguros Inteligente**.

---

## 1. Visão Geral do Produto

O **SCSI** é um SaaS multi tenant para corretoras de seguros, construído para centralizar a gestão operacional, comercial, documental, financeira e analítica de uma corretora em uma única plataforma web responsiva.

O sistema deve permitir que cada corretora opere em ambiente lógico isolado, com seus próprios usuários, clientes, seguradoras, propostas, apólices, sinistros, renovações, comissões, anexos, relatórios, CRM e agentes de IA.

O produto será desenvolvido com foco em:

- Gestão completa da carteira de seguros.
- Organização comercial por CRM, pipeline e kanban.
- Controle de propostas, apólices, itens cobertos, sinistros, endossos e renovações.
- Gestão de agentes, produtores, comissões e repasses.
- Dashboard executivo com métricas e insights.
- Relatórios PDF e CSV.
- IA integrada para resumos e chat operacional restrito aos dados da corretora.
- Deploy robusto em VPS Ubuntu usando Docker Swarm, Traefik, TLS wildcard e Cloudflare DNS-01.

### 1.1 Princípios do Produto

| Princípio | Aplicação prática |
|---|---|
| Multi tenant seguro | Todos os dados sensíveis devem possuir vínculo com `Brokerage` e validação de acesso por tenant. |
| Operação não bloqueante | Processos pesados, IA, relatórios e exportações devem ser executados com Celery. |
| UI/UX consistente | O frontend deve seguir rigorosamente `@design_system/design-system.html`. |
| Segurança por padrão | Rotas privadas, arquivos protegidos, secrets fora do repositório e isolamento de rede em produção. |
| Manutenibilidade | Apps Django separados por domínio, services, managers e permissões reutilizáveis. |
| Produto executável | O PRD deve orientar diretamente implementação, arquitetura, deploy e sprints. |

---

## 2. Objetivos do Produto

### 2.1 Objetivo Principal

Criar um sistema SaaS multi tenant para corretoras de seguros capaz de centralizar operações comerciais, administrativas, financeiras, documentais e analíticas, com segurança de dados entre corretoras e suporte a automações com IA.

### 2.2 Objetivos Específicos

- Permitir cadastro e administração de corretoras, usuários e permissões.
- Permitir login obrigatório por email usando autenticação nativa do Django.
- Gerenciar clientes, seguradoras, ramos de seguro, propostas, apólices, sinistros, endossos e renovações.
- Permitir anexos protegidos em clientes, propostas, apólices e sinistros.
- Criar apólices automaticamente a partir de propostas aprovadas.
- Gerenciar agentes, produtores, comissões e repasses.
- Exibir CRM em grid e kanban com pipeline personalizável.
- Permitir cards arrastáveis entre etapas do kanban.
- Disponibilizar dashboard com métricas, gráficos e funil de negociações/leads.
- Exportar relatórios em PDF e CSV.
- Integrar IA para resumos assíncronos e chat com agente operacional.
- Garantir que a IA responda somente com base nos dados do tenant do usuário.
- Criar documentação técnica com MKDocs e Mermaid.
- Preparar deploy local com Docker Compose e produção com Docker Swarm.
- Configurar Traefik com TLS wildcard para `scsi.digital` e `*.scsi.digital` via Cloudflare DNS-01.

---

## 3. Problema que o Sistema Resolve

Corretoras de seguros normalmente operam com dados distribuídos em planilhas, pastas de arquivos, emails, sistemas legados, conversas de WhatsApp e processos manuais. Isso cria problemas de produtividade, segurança, rastreabilidade e tomada de decisão.

### 3.1 Dores Principais

| Dor | Impacto |
|---|---|
| Dados espalhados | Dificulta consulta rápida de clientes, propostas, apólices e sinistros. |
| Falta de visão comercial | Leads e negociações ficam sem acompanhamento padronizado. |
| Controle manual de comissões | Aumenta risco de erro em repasses para agentes e produtores. |
| Arquivos sem proteção | Pode expor documentos sensíveis de clientes e apólices. |
| Relatórios manuais | Consome tempo e reduz confiabilidade das análises. |
| Ausência de IA contextual | Usuários precisam ler manualmente históricos longos de clientes, apólices ou sinistros. |
| Falta de isolamento multi tenant | Sistemas mal projetados podem vazar dados entre corretoras. |

### 3.2 Solução Proposta

O SCSI resolve essas dores com uma plataforma centralizada, segura e orientada por tenant, combinando gestão operacional, CRM, relatórios, IA e infraestrutura pronta para produção.

---

## 4. Público-Alvo

### 4.1 Público Primário

- Corretoras de seguros pequenas e médias.
- Corretoras em processo de digitalização.
- Corretoras que trabalham com agentes e produtores parceiros.
- Administradores que precisam acompanhar carteira, comissões, renovações e sinistros.

### 4.2 Público Secundário

- Gerentes comerciais de corretoras.
- Produtores/corretores finais.
- Agentes parceiros, pessoas físicas ou empresas.
- Equipes administrativas responsáveis por documentação, relatórios e atendimento.

### 4.3 Perfil de Adoção Inicial

O lançamento inicial deve priorizar corretoras que aceitam operar no plano free, com recursos essenciais habilitados e planos pagos exibidos como **em breve**.

---

## 5. Escopo do Produto

### 5.1 Escopo Inicial Incluído

- Landing page em `scsi.digital`.
- Criação de conta com cadastro da corretora.
- Planos fictícios, com apenas plano free habilitado.
- Login por email e recuperação de senha via recursos nativos do Django.
- Gestão de usuários, papéis e permissões.
- Gestão de clientes.
- Gestão de seguradoras.
- Gestão de ramos de seguro.
- Gestão de propostas.
- Geração automática de apólice a partir de proposta.
- Gestão de apólices.
- Gestão de itens cobertos.
- Gestão de sinistros vinculados a itens cobertos de apólices.
- Gestão de endossos.
- Gestão de renovações.
- Gestão de agentes, produtores, comissões e repasses.
- CRM com grid e kanban.
- Pipeline kanban personalizável.
- Dashboard com métricas, gráficos e funil.
- Relatórios de gestão, carteira, comissão e repasse.
- Exportação PDF e CSV.
- IA para resumo de cliente, proposta, apólice, sinistro e negociação.
- Chat com agente de IA e sessões salvas por usuário.
- Admin Django para entidades internas.
- Anexos protegidos em entidades críticas.
- Documentação com MKDocs.
- Deploy local e produção com Docker.

### 5.2 Escopo Técnico Inicial

- Backend Django.
- PostgreSQL.
- Celery com RabbitMQ.
- Redis como result backend e cache.
- Docker Compose local.
- Docker Swarm produção.
- Traefik com TLS wildcard.
- Cloudflare DNS-01.
- GHCR para imagem da aplicação.

---

## 6. Fora de Escopo Inicial

Os itens abaixo não devem ser implementados no escopo inicial do PRD:

- Gateways de pagamento.
- Cobrança real de planos pagos.
- Integração com CRM externo.
- Integração com seguradoras externas.
- Integração com WhatsApp, email marketing ou telefonia.
- Storage externo pago.
- Sentry, Datadog ou observabilidade paga.
- Arquitetura single tenant.
- Exposição pública de media.
- Implementação de testes automatizados neste PRD.
- Aplicativo mobile nativo.
- Multi idioma.
- Marketplace de parceiros.
- Assinatura digital.
- OCR de documentos.
- Cálculo automático com APIs oficiais de seguradoras.

---

## 7. Personas e Perfis de Usuário

### 7.1 Personas

| Persona | Descrição | Necessidades principais |
|---|---|---|
| Dono da corretora | Responsável pelo negócio e resultados. | Dashboard, relatórios, carteira, comissões e controle de usuários. |
| Administrador | Opera cadastros, usuários e configurações. | Gestão ampla das entidades e segurança. |
| Gerente comercial | Acompanha pipeline, leads, propostas e equipe. | CRM, kanban, métricas comerciais e relatórios. |
| Agente parceiro | Pessoa ou empresa que vende seguros para a corretora. | Acompanhar produção, propostas e repasses. |
| Produtor | Corretor final que atende clientes e fecha vendas. | Clientes, propostas, apólices, renovações e sinistros. |
| Analista operacional | Cuida de documentação, anexos, apólices e sinistros. | Fluxos organizados, busca, filtros e arquivos protegidos. |

### 7.2 Perfis de Usuário Sugeridos

| Papel interno | Permissões esperadas |
|---|---|
| `owner` | Acesso total ao tenant, usuários, relatórios, comissões e configurações. |
| `admin` | Acesso administrativo amplo dentro da corretora. |
| `manager` | Gestão comercial, CRM, propostas, relatórios e equipe. |
| `agent` | Acesso limitado aos próprios produtores, propostas e comissões vinculadas. |
| `producer` | Acesso aos próprios clientes, propostas, apólices e sinistros permitidos. |
| `operator` | Acesso operacional a cadastros, anexos, propostas e sinistros. |
| `viewer` | Acesso somente leitura conforme escopo concedido. |

---

## 8. Hierarquia de Usuários, Agentes e Produtores

### 8.1 Regras de Domínio

- A corretora possui dono, gerente ou administrador.
- Uma corretora pode ter vários agentes.
- Agentes podem ser pessoas ou empresas parceiras que vendem seguros para a corretora.
- Um agente pode ter vários produtores.
- Produtores são os corretores finais.
- Um produtor pode trabalhar para um agente ou diretamente para a corretora.
- A comissão é paga para a corretora.
- A corretora repassa parte da comissão para agentes e produtores.

### 8.2 Estrutura Hierárquica

```mermaid
graph TD
    A[Brokerage / Corretora] --> B[Owner]
    A --> C[Admin]
    A --> D[Manager]
    A --> E[Agent]
    A --> F[Direct Producer]
    E --> G[Producer]
    F --> H[Clients]
    G --> I[Clients]
    H --> J[Proposals]
    I --> K[Proposals]
    J --> L[Policies]
    K --> M[Policies]
```

### 8.3 Regras de Acesso por Hierarquia

| Usuário | Pode visualizar | Pode alterar |
|---|---|---|
| Owner | Tudo no tenant. | Tudo no tenant. |
| Admin | Tudo no tenant, exceto limitações futuras de billing real. | Cadastros, usuários, entidades e configurações. |
| Manager | Carteira, CRM, propostas e equipe vinculada. | Pipeline, propostas, relatórios e acompanhamento. |
| Agent | Dados vinculados ao agente e seus produtores. | Dados permitidos conforme papel. |
| Producer | Dados próprios ou atribuídos. | Clientes e negociações permitidas. |
| Operator | Entidades operacionais autorizadas. | Dados cadastrais e anexos permitidos. |
| Viewer | Dados autorizados em leitura. | Não altera. |

---

## 9. Requisitos Funcionais Detalhados

### 9.1 Gestão de Usuários, Autenticação e Permissões

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-001 | Login por email | O sistema deve usar autenticação nativa do Django com `email` como identificador principal. |
| RF-002 | Cadastro de conta | A landing page deve permitir criação de conta com corretora, CNPJ, Razão Social e plano. |
| RF-003 | Recuperação de senha | Usar views e recursos nativos do Django para reset por email. |
| RF-004 | Perfis de usuário | Implementar papéis por tenant: owner, admin, manager, agent, producer, operator e viewer. |
| RF-005 | Admin Django | Todas as entidades principais devem ser gerenciáveis pelo Admin Django com filtros por tenant. |

### 9.2 Cadastros Base

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-006 | Clientes | Cadastro completo de clientes pessoa física ou jurídica. |
| RF-007 | Seguradoras | Cadastro de seguradoras por tenant. |
| RF-008 | Ramos de seguro | Cadastro de ramos como auto, vida, residencial, frota, viagem e outros. |
| RF-009 | Coberturas | Gestão de coberturas associáveis a propostas e apólices. |
| RF-010 | Itens cobertos | Propostas e apólices devem permitir um ou mais itens cobertos. |

### 9.3 Propostas e Apólices

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-011 | Propostas | Criar, editar, listar, filtrar e detalhar propostas. |
| RF-012 | Geração de apólice | Botão `Gerar apólice` dentro da proposta deve criar uma apólice baseada nos dados da proposta. |
| RF-013 | Apólices | Criar, editar, listar, filtrar e detalhar apólices. |
| RF-014 | Itens de apólice | Uma apólice pode ter múltiplos itens cobertos. |
| RF-015 | Renovações | Gerenciar vencimentos, status e oportunidades de renovação. |

### 9.4 Sinistros e Endossos

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-016 | Sinistros | Criar, editar, listar, filtrar e detalhar sinistros. |
| RF-017 | Vínculo obrigatório | Todo sinistro deve estar vinculado a um item coberto de uma apólice. |
| RF-018 | Endossos | Gerenciar alterações de apólices por endosso. |
| RF-019 | Histórico operacional | Propostas, apólices, sinistros e endossos devem registrar status e eventos relevantes. |

### 9.5 Anexos

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-020 | Anexos em clientes | Permitir upload de arquivos vinculados a clientes. |
| RF-021 | Anexos em propostas | Permitir upload de arquivos vinculados a propostas. |
| RF-022 | Anexos em apólices | Permitir upload de arquivos vinculados a apólices. |
| RF-023 | Anexos em sinistros | Permitir upload de arquivos vinculados a sinistros. |
| RF-024 | Media protegida | Nenhum arquivo pode ser servido publicamente sem validação de acesso. |

### 9.6 CRM e Pipeline

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-025 | CRM grid | Exibir negociações em tabela com filtros e busca. |
| RF-026 | CRM kanban | Exibir negociações por etapas em kanban. |
| RF-027 | Pipeline personalizável | Permitir editar etapas, cores, ordem e nomes. |
| RF-028 | Drag and drop | Cards devem ser arrastáveis entre etapas. |
| RF-029 | Funil | Dashboard deve exibir gráfico de funil de negociações/leads por nível. |

### 9.7 Comissões e Repasses

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-030 | Agentes | Cadastrar agentes pessoas físicas ou jurídicas. |
| RF-031 | Produtores | Cadastrar produtores vinculados a agentes ou diretamente à corretora. |
| RF-032 | Comissão da corretora | Registrar comissão recebida pela corretora. |
| RF-033 | Repasse | Calcular repasses para agentes e produtores. |
| RF-034 | Relatórios | Gerar relatórios de comissão e repasse. |

### 9.8 Relatórios, Dashboard e Exportações

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-035 | Menu de relatórios | Relatórios devem ter menu e tela dedicados. |
| RF-036 | PDF | Exportar relatórios em PDF com ReportLab e PyPDF. |
| RF-037 | CSV | Exportar relatórios em CSV. |
| RF-038 | Dashboard | Exibir visão geral, métricas, gráficos e insights da corretora. |

### 9.9 IA

| ID | Requisito | Detalhamento |
|---|---|---|
| RF-039 | Resumo com IA | Botão `Resumir com IA` em clientes, propostas, apólices, sinistros e negociações. |
| RF-040 | Execução assíncrona | O resumo deve rodar em segundo plano via Celery. |
| RF-041 | Persistência do resumo | O resultado deve ser salvo em campo de texto da entidade correspondente. |
| RF-042 | Chat com IA | Tela de chat com agente de IA no menu lateral. |
| RF-043 | Sessões salvas | Usuário pode criar sessões de chat salvas por usuário. |
| RF-044 | Tools por tenant | Agente acessa apenas dados da corretora do usuário. |
| RF-045 | Streaming | Chat deve exibir efeito stream. |
| RF-046 | Markdown | Respostas da IA devem ser em Markdown e renderizadas como HTML. |

---

## 10. Requisitos Não Funcionais Detalhados

### 10.1 Usabilidade e Interface

| ID | Requisito | Critério |
|---|---|---|
| RNF-001 | Responsividade | Interface deve funcionar em desktop, tablet e mobile. |
| RNF-002 | Design system | Todas as telas devem respeitar `@design_system/design-system.html`. |
| RNF-003 | Contraste | Textos, botões e gráficos devem ter boa legibilidade. |
| RNF-004 | Jornadas fluidas | Usuário não deve ser bloqueado por tarefas pesadas. |
| RNF-005 | Estados visuais | Botões de tasks devem mostrar loading e mensagem de processamento. |

### 10.2 Segurança

| ID | Requisito | Critério |
|---|---|---|
| RNF-006 | Rotas privadas | Todas as rotas internas exigem autenticação. |
| RNF-007 | Isolamento tenant | Dados de corretoras diferentes nunca devem se misturar. |
| RNF-008 | Media protegida | Arquivos devem exigir autenticação e autorização por tenant. |
| RNF-009 | Secrets | Segredos de produção não devem ser versionados ou expostos em texto puro. |
| RNF-010 | Produção segura | `DEBUG=False` obrigatório em produção. |

### 10.3 Performance e Escalabilidade

| ID | Requisito | Critério |
|---|---|---|
| RNF-011 | Processos pesados | Relatórios, IA e tarefas longas devem usar Celery. |
| RNF-012 | Cache | Redis deve ser usado para cache da aplicação. |
| RNF-013 | Filtros eficientes | Querysets devem usar índices e filtros por tenant. |
| RNF-014 | Não bloqueante | Nenhum processo pesado deve bloquear requisição web. |

### 10.4 Operação em Produção

| ID | Requisito | Critério |
|---|---|---|
| RNF-015 | Healthchecks | Todos os serviços do Swarm devem ter healthcheck. |
| RNF-016 | Restart policy | Serviços devem usar `restart_policy` com `on-failure`, `delay`, `max_attempts` e `window`. |
| RNF-017 | Resources | Serviços devem ter limits e reservations de CPU e memória. |
| RNF-018 | Rollback | App deve usar `update_config` com `order: start-first` e `failure_action: rollback`. |
| RNF-019 | Startup ordenado | Serviços não devem entrar em crash-loop por dependências não prontas. |
| RNF-020 | Static files | `collectstatic` deve usar `--clear` no entrypoint do app. |

---

## 11. Arquitetura Geral do Sistema

### 11.1 Stack Obrigatória

| Camada | Tecnologia |
|---|---|
| Backend | Python superior a 3.13, Django superior a 6.0 |
| Banco | PostgreSQL |
| Assíncrono | Celery |
| Broker | RabbitMQ |
| Result backend e cache | Redis |
| Env | django-environ |
| Admin tasks | dj-celery-panel |
| PDF | ReportLab e PyPDF |
| IA | LangChain superior a 1.0, LangGraph, OpenAI GPT-5.5-mini |
| Local | Docker Compose |
| Produção | Docker Swarm em VPS Ubuntu |
| Proxy/LB | Traefik |
| Registry | GHCR: `ghcr.io/pycodebr/scsi_v1` |
| Docs | MKDocs em `docs/` com Mermaid |

### 11.2 Componentes Principais

| Componente | Responsabilidade |
|---|---|
| `django_app` | Aplicação web, views, templates, APIs internas, admin, autenticação e autorização. |
| `postgresql` | Persistência relacional dos dados de negócio e multi tenant. |
| `celery_worker` | Execução de tarefas assíncronas como IA, PDF, CSV e notificações. |
| `celery_beat` | Agendamento periódico de tarefas como renovações e rotinas operacionais. |
| `rabbitmq` | Broker de mensagens do Celery. |
| `redis` | Result backend do Celery e cache da aplicação. |
| `traefik` | Entrada HTTP/HTTPS, roteamento, TLS wildcard e load balancing. |

### 11.3 Diagrama de Arquitetura

```mermaid
flowchart TB
    U[Usuário Web] --> CF[Cloudflare DNS]
    CF --> T[Traefik HTTPS]
    T --> APP[django_app]

    APP --> DB[(PostgreSQL)]
    APP --> REDIS[(Redis Cache / Celery Results)]
    APP --> RABBIT[(RabbitMQ Broker)]
    APP --> MEDIA[Protected Media Storage]

    APP -->|enqueue task| RABBIT
    RABBIT --> CW[celery_worker]
    CB[celery_beat] --> RABBIT
    CW --> DB
    CW --> REDIS
    CW --> AI[OpenAI GPT-5.5-mini]
    CW --> PDF[ReportLab / PyPDF]

    APP --> ADMIN[Django Admin]
    APP --> DOCS[MKDocs Docs]
```

### 11.4 Comunicação entre Serviços

- O tráfego externo chega apenas por Traefik.
- O app Django é o único serviço de aplicação exposto por Traefik.
- PostgreSQL, Redis e RabbitMQ devem ficar em rede interna.
- `celery_worker` e `celery_beat` não podem se conectar à rede `traefik_public`.
- Serviços que precisam acessar APIs externas devem usar `scsi_v1_egress`.
- Media protegida deve ser servida via view autenticada, nunca diretamente como diretório público.

---

## 12. Arquitetura Multi Tenant

### 12.1 Modelo Escolhido

O sistema deve usar **arquitetura multi tenant compartilhada**, com um único banco PostgreSQL e tabelas compartilhadas. A separação de corretoras deve ser feita por campos-chave nos models, filtros, permissões, middleware, services e managers.

### 12.2 Entidade Tenant

A entidade principal do tenant será `Brokerage`.

Todo model com dados sensíveis deve possuir vínculo direto ou indireto com `Brokerage`.

Exemplos:

- `Client.brokerage`
- `Insurer.brokerage`
- `Proposal.brokerage`
- `Policy.brokerage`
- `Claim.brokerage`
- `Attachment.brokerage`
- `AIAgentSession.brokerage`

### 12.3 Resolução do Tenant Atual

O tenant atual deve ser resolvido a partir do usuário autenticado e seu vínculo ativo com a corretora.

Fluxo recomendado:

```mermaid
sequenceDiagram
    participant User as Usuário
    participant Middleware as CurrentTenantMiddleware
    participant DB as PostgreSQL
    participant View as Class Based View

    User->>Middleware: Requisição autenticada
    Middleware->>DB: Busca membership ativa do usuário
    DB-->>Middleware: Brokerage atual
    Middleware->>View: request.current_brokerage
    View->>DB: Queryset filtrado por brokerage
    DB-->>View: Apenas dados do tenant
```

### 12.4 Middleware

Criar `CurrentTenantMiddleware` com responsabilidades:

- Exigir autenticação em rotas privadas.
- Identificar `request.current_brokerage`.
- Bloquear acesso quando o usuário não tiver vínculo ativo com corretora.
- Nunca aceitar `brokerage_id` enviado pelo frontend como fonte confiável.
- Permitir rotas públicas da landing page, login, cadastro, reset de senha e `/health/`.

### 12.5 Managers e Querysets

Criar managers tenant-aware para models sensíveis.

Exemplo conceitual:

```python
class TenantQuerySet(models.QuerySet):
    def for_brokerage(self, brokerage):
        return self.filter(brokerage=brokerage)

class TenantManager(models.Manager):
    def get_queryset(self):
        return TenantQuerySet(self.model, using=self._db)

    def for_brokerage(self, brokerage):
        return self.get_queryset().for_brokerage(brokerage)
```

### 12.6 Regra Crítica de Queryset

Nenhuma view, service, task, tool de IA ou exportação deve consultar dados sensíveis sem filtro por tenant.

Padrão obrigatório:

```python
Proposal.objects.for_brokerage(request.current_brokerage)
```

Padrão proibido:

```python
Proposal.objects.all()
```

### 12.7 Prevenção de Vazamento entre Corretoras

Medidas obrigatórias:

- Filtrar todos os querysets por `brokerage`.
- Validar `brokerage` em `get_object()` de todas as Class Based Views privadas.
- Usar services que recebam `brokerage` explicitamente.
- Usar permissões por objeto e tenant.
- Incluir `brokerage` em anexos e entidades filhas.
- Validar tenant em tasks Celery com `brokerage_id` passado explicitamente.
- Validar tenant em tools da IA antes de retornar qualquer dado.
- No Admin Django, filtrar e exibir `brokerage` de forma clara.
- Nunca confiar em IDs enviados pelo frontend sem verificar se pertencem ao tenant atual.

---

## 13. Apps Django Sugeridos

Os apps Django devem ficar na raiz do projeto, separados por domínio. O app principal deve se chamar `core` e o app base compartilhado deve se chamar `base`.

| App | Responsabilidade |
|---|---|
| `core` | URLs principais, healthcheck, landing, layout global e configurações centrais. |
| `base` | Models abstratos, managers, mixins, permissions, utilities e helpers compartilhados. |
| `accounts` | Custom user, login por email, memberships, perfis e permissões. |
| `brokerages` | Corretoras, planos fictícios e cadastro inicial do tenant. |
| `clients` | Clientes e dados cadastrais. |
| `insurers` | Seguradoras. |
| `insurance_lines` | Ramos de seguro e coberturas. |
| `proposals` | Propostas, itens cobertos de proposta e geração de apólice. |
| `policies` | Apólices, itens cobertos, renovações e endossos. |
| `claims` | Sinistros vinculados a itens cobertos. |
| `crm` | Pipeline, etapas, negociações, grid e kanban. |
| `commissions` | Agentes, produtores, comissões e repasses. |
| `attachments` | Uploads, validação e entrega protegida de arquivos. |
| `reports` | Relatórios, exportações PDF e CSV. |
| `dashboard` | Métricas, gráficos e insights. |
| `ai_agents` | LangChain, LangGraph, resumos, chat, sessions e tools. |
| `notifications` | Notificações in-app de tasks e eventos. |
| `docs_portal` | Integração ou rotas auxiliares para documentação, caso necessário. |

### 13.1 Convenções Obrigatórias

- Usar apenas um arquivo `settings.py`.
- Usar `.venv` na raiz.
- Manter `requirements.txt` atualizado na raiz.
- Usar aspas simples no código.
- Seguir PEP8.
- Usar Class Based Views sempre que possível.
- Signals, quando usados, devem ficar em `signals.py` dentro da app correspondente.
- Todo model/tabela deve conter `created_at` e `updated_at`.
- Timezone obrigatório: `America/Sao_Paulo`.

---

## 14. Modelagem Inicial de Dados

### 14.1 Models Base

| Model | App | Campos principais |
|---|---|---|
| `TimeStampedModel` | `base` | `created_at`, `updated_at` |
| `TenantOwnedModel` | `base` | `brokerage`, `created_at`, `updated_at` |
| `User` | `accounts` | `email`, `first_name`, `last_name`, `is_active`, `is_staff` |
| `Brokerage` | `brokerages` | `name`, `legal_name`, `cnpj`, `slug`, `plan`, `is_active` |
| `BrokerageMembership` | `accounts` | `user`, `brokerage`, `role`, `is_active` |

### 14.2 Models de Domínio

| Model | App | Campos principais | Regra de tenant |
|---|---|---|---|
| `Client` | `clients` | `brokerage`, `type`, `name`, `document`, `email`, `phone`, `status` | Direto por `brokerage`. |
| `Insurer` | `insurers` | `brokerage`, `name`, `cnpj`, `contact_email`, `phone` | Direto por `brokerage`. |
| `InsuranceLine` | `insurance_lines` | `brokerage`, `name`, `description`, `is_active` | Direto por `brokerage`. |
| `Coverage` | `insurance_lines` | `brokerage`, `insurance_line`, `name`, `description` | Direto por `brokerage`. |
| `Proposal` | `proposals` | `brokerage`, `client`, `insurer`, `insurance_line`, `status`, `premium_amount`, `commission_amount`, `ai_summary` | Direto por `brokerage`. |
| `ProposalCoveredItem` | `proposals` | `brokerage`, `proposal`, `item_type`, `description`, `metadata` | Direto por `brokerage`. |
| `Policy` | `policies` | `brokerage`, `proposal`, `client`, `insurer`, `policy_number`, `status`, `start_date`, `end_date`, `ai_summary` | Direto por `brokerage`. |
| `PolicyCoveredItem` | `policies` | `brokerage`, `policy`, `source_proposal_item`, `item_type`, `description`, `metadata` | Direto por `brokerage`. |
| `Claim` | `claims` | `brokerage`, `policy`, `covered_item`, `claim_number`, `status`, `opened_at`, `ai_summary` | Direto por `brokerage`. |
| `Endorsement` | `policies` | `brokerage`, `policy`, `type`, `status`, `effective_date`, `description` | Direto por `brokerage`. |
| `Renewal` | `policies` | `brokerage`, `policy`, `status`, `due_date`, `new_proposal` | Direto por `brokerage`. |
| `Agent` | `commissions` | `brokerage`, `name`, `type`, `document`, `default_commission_rate` | Direto por `brokerage`. |
| `Producer` | `commissions` | `brokerage`, `agent`, `name`, `document`, `default_commission_rate` | Direto por `brokerage`. |
| `Commission` | `commissions` | `brokerage`, `policy`, `proposal`, `gross_amount`, `brokerage_amount` | Direto por `brokerage`. |
| `CommissionSplit` | `commissions` | `brokerage`, `commission`, `recipient_type`, `agent`, `producer`, `amount`, `rate` | Direto por `brokerage`. |
| `Pipeline` | `crm` | `brokerage`, `name`, `is_default` | Direto por `brokerage`. |
| `PipelineStage` | `crm` | `brokerage`, `pipeline`, `name`, `color`, `position` | Direto por `brokerage`. |
| `Deal` | `crm` | `brokerage`, `client`, `proposal`, `stage`, `title`, `value`, `status`, `ai_summary` | Direto por `brokerage`. |
| `Attachment` | `attachments` | `brokerage`, `content_type`, `object_id`, `file`, `original_name`, `mime_type`, `size` | Direto por `brokerage`. |
| `ReportExport` | `reports` | `brokerage`, `user`, `report_type`, `format`, `status`, `file` | Direto por `brokerage`. |
| `AIAgentSession` | `ai_agents` | `brokerage`, `user`, `title`, `status` | Direto por `brokerage`. |
| `AIAgentMessage` | `ai_agents` | `brokerage`, `session`, `role`, `content_markdown` | Direto por `brokerage`. |
| `Notification` | `notifications` | `brokerage`, `user`, `title`, `message`, `status`, `link_url` | Direto por `brokerage`. |

### 14.3 ERD Inicial

```mermaid
erDiagram
    Brokerage ||--o{ BrokerageMembership : has
    User ||--o{ BrokerageMembership : belongs_to
    Brokerage ||--o{ Client : owns
    Brokerage ||--o{ Insurer : owns
    Brokerage ||--o{ InsuranceLine : owns
    InsuranceLine ||--o{ Coverage : has

    Brokerage ||--o{ Proposal : owns
    Client ||--o{ Proposal : has
    Insurer ||--o{ Proposal : receives
    InsuranceLine ||--o{ Proposal : classifies
    Proposal ||--o{ ProposalCoveredItem : has
    Proposal ||--o| Policy : generates

    Brokerage ||--o{ Policy : owns
    Policy ||--o{ PolicyCoveredItem : has
    Policy ||--o{ Claim : has
    PolicyCoveredItem ||--o{ Claim : affected_by
    Policy ||--o{ Endorsement : has
    Policy ||--o{ Renewal : renews

    Brokerage ||--o{ Agent : owns
    Agent ||--o{ Producer : has
    Brokerage ||--o{ Producer : owns
    Policy ||--o{ Commission : generates
    Commission ||--o{ CommissionSplit : splits
    Agent ||--o{ CommissionSplit : receives
    Producer ||--o{ CommissionSplit : receives

    Brokerage ||--o{ Pipeline : owns
    Pipeline ||--o{ PipelineStage : has
    PipelineStage ||--o{ Deal : contains
    Client ||--o{ Deal : has
    Proposal ||--o{ Deal : may_link

    Brokerage ||--o{ Attachment : owns
    Brokerage ||--o{ ReportExport : owns
    Brokerage ||--o{ AIAgentSession : owns
    AIAgentSession ||--o{ AIAgentMessage : has
    Brokerage ||--o{ Notification : owns
```

### 14.4 Campos de Auditoria

Todos os models concretos devem possuir:

```python
created_at = models.DateTimeField(auto_now_add=True)
updated_at = models.DateTimeField(auto_now=True)
```

Quando útil, adicionar:

- `created_by`
- `updated_by`
- `deleted_at`, apenas se soft delete for validado posteriormente.

**Decisão técnica a validar:** uso de soft delete no MVP ou exclusão física controlada.

---

## 15. Permissões, Segurança e Isolamento de Dados

### 15.1 Autenticação

- Usar sistema nativo de autenticação do Django.
- Implementar `User` customizado no início do projeto, com `USERNAME_FIELD = 'email'`.
- `email` deve ser único.
- Login por username não deve ser usado na interface.
- Recuperação de senha deve usar fluxo nativo do Django com email.

### 15.2 Autorização

A autorização deve combinar:

- Autenticação obrigatória.
- Membership ativa no tenant.
- Papel do usuário.
- Permissão por entidade.
- Validação por objeto.

### 15.3 Matriz de Permissões Inicial

| Entidade | Owner | Admin | Manager | Agent | Producer | Operator | Viewer |
|---|---:|---:|---:|---:|---:|---:|---:|
| Usuários | CRUD | CRUD | R | - | - | - | - |
| Clientes | CRUD | CRUD | CRUD | R parcial | CRUD parcial | CRUD | R |
| Seguradoras | CRUD | CRUD | R | R | R | CRUD | R |
| Ramos/coberturas | CRUD | CRUD | R | R | R | CRUD | R |
| Propostas | CRUD | CRUD | CRUD | Parcial | Parcial | CRUD | R |
| Apólices | CRUD | CRUD | CRUD | Parcial | Parcial | CRUD | R |
| Sinistros | CRUD | CRUD | CRUD | Parcial | Parcial | CRUD | R |
| Comissões | CRUD | CRUD | R | R parcial | R parcial | R | R |
| Relatórios | Todos | Todos | Operacionais | Parciais | Parciais | Operacionais | R |
| IA | Todos | Todos | Permitido | Parcial | Parcial | Permitido | R se habilitado |
| Admin Django | Sim | Parcial | Não | Não | Não | Não | Não |

### 15.4 Padrões de Segurança em Views

- Usar `LoginRequiredMixin` em rotas privadas.
- Usar mixins tenant-aware para `get_queryset()`.
- Validar objeto em `get_object()`.
- Nunca buscar objeto apenas por `pk` sem tenant.
- Class Based Views sempre que possível.

Exemplo conceitual:

```python
class TenantQuerysetMixin:
    tenant_field = 'brokerage'

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(**{self.tenant_field: self.request.current_brokerage})
```

### 15.5 Padrões de Segurança em Services

Services devem receber `brokerage` como argumento obrigatório:

```python
def generate_policy_from_proposal(*, brokerage, proposal, user):
    if proposal.brokerage_id != brokerage.id:
        raise PermissionDenied('Proposta não pertence à corretora atual.')
```

### 15.6 Segurança no Admin Django

- Filtrar querysets por tenant quando o usuário admin não for superuser global.
- Exibir coluna `brokerage` em entidades sensíveis.
- Bloquear alteração manual de `brokerage` quando puder causar vazamento.
- Usar filtros por status, tenant, datas e responsáveis.

### 15.7 Segurança em Tasks Celery

Tasks devem receber IDs explícitos e revalidar tenant:

```python
@shared_task
def summarize_proposal_task(brokerage_id, proposal_id, user_id):
    proposal = Proposal.objects.filter(
        brokerage_id=brokerage_id,
        id=proposal_id,
    ).first()

    if proposal is None:
        return {'status': 'not_found'}
```

---

## 16. Gestão de Arquivos e Media Protegida

### 16.1 Regra Central

Nenhum arquivo de cliente, proposta, apólice ou sinistro pode ser exposto publicamente sem autenticação e validação de acesso.

### 16.2 Entidade `Attachment`

Campos recomendados:

| Campo | Tipo | Descrição |
|---|---|---|
| `brokerage` | FK | Tenant dono do arquivo. |
| `content_type` | FK | Tipo da entidade vinculada. |
| `object_id` | UUID/int | ID da entidade vinculada. |
| `content_object` | GenericForeignKey | Objeto dono do anexo. |
| `file` | FileField | Caminho físico do arquivo. |
| `original_name` | CharField | Nome original enviado. |
| `mime_type` | CharField | MIME detectado. |
| `size` | PositiveIntegerField | Tamanho em bytes. |
| `uploaded_by` | FK User | Usuário que enviou. |
| `created_at` | DateTime | Data de criação. |
| `updated_at` | DateTime | Data de atualização. |

### 16.3 Estratégia de Caminho

Arquivos devem ser armazenados em caminho segregado por tenant:

```text
media/protected/brokerages/{brokerage_id}/{entity_type}/{object_id}/{uuid_filename}
```

### 16.4 Download Protegido

Criar view autenticada:

```text
GET /attachments/<uuid:attachment_id>/download/
```

Fluxo:

1. Usuário autenticado solicita download.
2. View busca `Attachment` filtrando por `brokerage=request.current_brokerage`.
3. Service valida permissão do usuário sobre a entidade vinculada.
4. Arquivo é retornado via resposta protegida.
5. Caso não autorizado, retornar 403.
6. Caso não exista no tenant, retornar 404.

### 16.5 Regras de Upload

- Validar tamanho máximo por arquivo.
- Validar extensões permitidas.
- Registrar `mime_type`.
- Registrar usuário responsável.
- Nunca aceitar caminho de arquivo fornecido pelo usuário.
- Gerar nome interno com UUID.

**Decisão técnica a validar:** limites exatos de tamanho e tipos permitidos por entidade.

---

## 17. Fluxos Principais do Sistema

### 17.1 Cadastro de Nova Corretora

```mermaid
sequenceDiagram
    participant Visitor as Visitante
    participant Landing as Landing Page
    participant App as Django App
    participant DB as PostgreSQL

    Visitor->>Landing: Escolhe plano free
    Landing->>App: Envia dados da conta e corretora
    App->>DB: Cria User
    App->>DB: Cria Brokerage
    App->>DB: Cria BrokerageMembership owner
    App->>DB: Cria Pipeline padrão
    App-->>Visitor: Redireciona para dashboard
```

### 17.2 Criação de Proposta

1. Usuário acessa menu de propostas.
2. Clica em nova proposta.
3. Seleciona cliente, seguradora, ramo, agente/produtor e dados financeiros.
4. Adiciona itens cobertos.
5. Salva proposta no tenant atual.
6. Sistema registra status inicial.
7. Proposta pode alimentar negociação no CRM.

### 17.3 Geração de Apólice

1. Usuário acessa detalhe da proposta.
2. Clica em `Gerar apólice`.
3. Service valida tenant, permissão e status da proposta.
4. Sistema cria `Policy` com base nos dados da proposta.
5. Sistema copia itens de `ProposalCoveredItem` para `PolicyCoveredItem`.
6. Sistema vincula apólice à proposta.
7. Sistema atualiza status da proposta.
8. Usuário é redirecionado ao detalhe da apólice.

### 17.4 Abertura de Sinistro

1. Usuário seleciona uma apólice.
2. Seleciona item coberto da apólice.
3. Informa dados do sinistro.
4. Sistema valida que item coberto pertence à apólice e ao tenant atual.
5. Sistema cria sinistro.
6. Usuário pode anexar documentos.

### 17.5 Resumo com IA

```mermaid
sequenceDiagram
    participant User as Usuário
    participant App as Django App
    participant Rabbit as RabbitMQ
    participant Worker as Celery Worker
    participant AI as GPT-5.5-mini
    participant DB as PostgreSQL
    participant UI as Interface

    User->>App: Clica em Resumir com IA
    App->>DB: Cria registro de task/notificação pendente
    App->>Rabbit: Enfileira task com brokerage_id e entity_id
    App-->>UI: Exibe loading e mensagem de processamento
    Rabbit->>Worker: Entrega task
    Worker->>DB: Busca dados filtrados por tenant
    Worker->>AI: Solicita resumo contextual
    AI-->>Worker: Retorna Markdown
    Worker->>DB: Salva resumo na entidade
    Worker->>DB: Cria notificação concluída
    UI->>DB: Consulta status/notificação
    UI-->>User: Exibe conclusão
```

---

## 18. Dashboard e Métricas

### 18.1 Objetivo

O dashboard deve oferecer visão executiva e operacional da corretora, com métricas úteis para gestão de carteira, vendas, renovações, sinistros, comissões e funil comercial.

### 18.2 Métricas Principais

| Métrica | Descrição |
|---|---|
| Total de clientes ativos | Quantidade de clientes ativos do tenant. |
| Propostas abertas | Propostas em status não finalizado. |
| Propostas aprovadas | Propostas convertidas em apólice. |
| Apólices ativas | Apólices vigentes. |
| Apólices a vencer | Apólices com vencimento nos próximos dias. |
| Sinistros abertos | Sinistros em andamento. |
| Prêmio total | Soma dos valores de prêmio em período filtrado. |
| Comissão bruta | Comissão total recebida pela corretora. |
| Repasses pendentes | Valores ainda não pagos a agentes/produtores. |
| Conversão do funil | Percentual por etapa do pipeline. |

### 18.3 Gráficos

- Funil de negociações/leads por nível.
- Propostas por status.
- Apólices por ramo de seguro.
- Comissões por período.
- Renovações próximas.
- Sinistros por status.
- Produção por agente/produtor.

### 18.4 Filtros

- Período.
- Seguradora.
- Ramo de seguro.
- Agente.
- Produtor.
- Status.
- Cliente.

### 18.5 Insights

O dashboard deve exibir insights simples baseados em dados:

- Maior fonte de propostas no período.
- Etapa com maior gargalo no funil.
- Apólices próximas do vencimento.
- Agentes/produtores com maior produção.
- Sinistros abertos há mais tempo.

---

## 19. CRM, Pipeline e Kanban

### 19.1 Objetivo

O CRM deve permitir acompanhamento visual e tabular das negociações, leads e oportunidades comerciais da corretora.

### 19.2 Entidades

| Entidade | Descrição |
|---|---|
| `Pipeline` | Agrupador de etapas comerciais. |
| `PipelineStage` | Etapa do funil com nome, cor e posição. |
| `Deal` | Negociação/leads vinculável a cliente e proposta. |

### 19.3 Pipeline Padrão

Ao criar uma corretora, o sistema deve criar pipeline padrão com etapas:

1. Novo lead.
2. Contato realizado.
3. Cotação em andamento.
4. Proposta enviada.
5. Negociação.
6. Fechado ganho.
7. Fechado perdido.

### 19.4 Kanban

Requisitos:

- Exibir colunas por etapa.
- Exibir cards por negociação.
- Permitir drag and drop entre etapas.
- Atualizar etapa do card de forma persistente.
- Respeitar permissões e tenant.
- Registrar data de mudança de etapa.

### 19.5 Grid

O grid deve possuir:

- Busca por cliente, título e status.
- Filtros por etapa, responsável, valor e data.
- Ordenação por data, valor e status.
- Ações rápidas para abrir detalhe, editar, criar proposta e resumir com IA.

---

## 20. Propostas, Apólices, Itens Cobertos, Sinistros e Endossos

### 20.1 Propostas

Uma proposta representa uma cotação ou oferta de seguro para um cliente.

Campos principais:

- Cliente.
- Seguradora.
- Ramo de seguro.
- Status.
- Valor de prêmio.
- Comissão estimada.
- Vigência proposta.
- Agente.
- Produtor.
- Itens cobertos.
- Coberturas.
- Observações.
- Resumo de IA.

### 20.2 Status de Proposta

| Status | Descrição |
|---|---|
| `draft` | Rascunho. |
| `quoted` | Cotada. |
| `sent` | Enviada ao cliente. |
| `negotiating` | Em negociação. |
| `approved` | Aprovada. |
| `rejected` | Rejeitada. |
| `converted` | Convertida em apólice. |
| `cancelled` | Cancelada. |

### 20.3 Geração de Apólice

Regras:

- Só permitir gerar apólice para proposta do tenant atual.
- Validar permissão do usuário.
- Bloquear geração duplicada se já houver apólice vinculada.
- Copiar dados principais da proposta para apólice.
- Copiar itens cobertos da proposta para a apólice.
- Copiar coberturas aplicáveis.
- Criar comissão com base nos dados financeiros, quando configurado.
- Atualizar status da proposta para `converted`.

### 20.4 Apólices

Uma apólice representa o contrato efetivo emitido.

Campos principais:

- Número da apólice.
- Proposta de origem.
- Cliente.
- Seguradora.
- Ramo de seguro.
- Data de início.
- Data de fim.
- Status.
- Prêmio.
- Comissão.
- Itens cobertos.
- Anexos.
- Resumo de IA.

### 20.5 Itens Cobertos

Exemplos:

- Automóvel.
- Casa.
- Frota.
- Viagem.
- Vida.
- Bem segurado.

Regras:

- Uma proposta pode ter mais de um item coberto.
- Uma apólice pode ter mais de um item coberto.
- Um item coberto de apólice pode nascer a partir de um item coberto de proposta.
- Todo sinistro deve estar vinculado a um item coberto de apólice.

### 20.6 Sinistros

Campos principais:

- Apólice.
- Item coberto.
- Número do sinistro.
- Status.
- Data de abertura.
- Data do evento.
- Descrição.
- Valor estimado.
- Valor indenizado.
- Anexos.
- Resumo de IA.

### 20.7 Endossos

Endossos representam alterações em apólices.

Tipos sugeridos:

- Inclusão de item.
- Remoção de item.
- Alteração cadastral.
- Alteração de cobertura.
- Alteração de vigência.
- Alteração financeira.

---

## 21. Gestão de Comissões e Repasses

### 21.1 Regra de Negócio

A comissão é paga para a corretora. A corretora repassa parte da comissão para agentes e produtores conforme regras configuradas ou informadas na proposta/apólice.

### 21.2 Entidades

| Entidade | Responsabilidade |
|---|---|
| `Agent` | Representa parceiro comercial pessoa física ou jurídica. |
| `Producer` | Representa corretor final vinculado a agente ou diretamente à corretora. |
| `Commission` | Representa comissão recebida ou prevista pela corretora. |
| `CommissionSplit` | Representa divisão da comissão entre corretora, agente e produtor. |

### 21.3 Cálculo de Comissão

Campos base:

- `premium_amount`: valor do prêmio.
- `commission_rate`: percentual de comissão.
- `gross_commission_amount`: comissão bruta.
- `brokerage_retained_amount`: valor retido pela corretora.
- `agent_amount`: repasse do agente.
- `producer_amount`: repasse do produtor.

Fórmula conceitual:

```text
gross_commission_amount = premium_amount * commission_rate
agent_amount = gross_commission_amount * agent_split_rate
producer_amount = gross_commission_amount * producer_split_rate
brokerage_retained_amount = gross_commission_amount - agent_amount - producer_amount
```

### 21.4 Regras de Validação

- A soma dos repasses não pode exceder a comissão bruta.
- Produtor pode estar vinculado a agente ou diretamente à corretora.
- Se produtor estiver vinculado a agente, a regra de repasse deve considerar ambos.
- Comissão deve estar vinculada a proposta, apólice ou ambas conforme momento do processo.
- Relatórios devem permitir filtrar por período, agente, produtor, seguradora e ramo.

### 21.5 Status de Comissão

| Status | Descrição |
|---|---|
| `estimated` | Comissão estimada na proposta. |
| `confirmed` | Comissão confirmada na apólice. |
| `received` | Comissão recebida pela corretora. |
| `partially_paid` | Repasses parcialmente pagos. |
| `paid` | Todos os repasses pagos. |
| `cancelled` | Comissão cancelada. |

---

## 22. Relatórios e Exportações PDF/CSV

### 22.1 Tela de Relatórios

O sistema deve possuir menu lateral e tela dedicada para relatórios.

Categorias:

- Gestão geral.
- Carteira.
- Propostas.
- Apólices.
- Sinistros.
- Renovações.
- Comissões.
- Repasses.
- CRM/funil.

### 22.2 Filtros Padrão

- Período inicial e final.
- Cliente.
- Seguradora.
- Ramo.
- Status.
- Agente.
- Produtor.
- Responsável.

### 22.3 Exportação CSV

- Gerar CSV com codificação UTF-8.
- Usar cabeçalhos em português brasileiro.
- Filtrar sempre por tenant.
- Processar exportações grandes via Celery.

### 22.4 Exportação PDF

- Usar ReportLab para geração.
- Usar PyPDF quando for necessário manipular, combinar ou pós-processar PDFs.
- Gerar layout com cabeçalho, filtros aplicados, tabela e rodapé.
- Salvar arquivo em media protegida como `ReportExport`.
- Notificar usuário ao finalizar.

### 22.5 Fluxo Assíncrono de Relatório

```mermaid
sequenceDiagram
    participant User as Usuário
    participant App as Django App
    participant Queue as RabbitMQ
    participant Worker as Celery Worker
    participant DB as PostgreSQL
    participant Media as Media Protegida
    participant Notification as Notificação

    User->>App: Solicita relatório PDF/CSV
    App->>DB: Cria ReportExport pending
    App->>Queue: Enfileira task
    App-->>User: Mostra processamento
    Queue->>Worker: Executa task
    Worker->>DB: Consulta dados por tenant
    Worker->>Media: Salva arquivo protegido
    Worker->>DB: Atualiza ReportExport completed
    Worker->>Notification: Cria notificação
```

---

## 23. Agentes de IA com LangChain e LangGraph

### 23.1 Objetivo

A IA deve apoiar a operação da corretora com resumos e respostas baseadas nos dados internos do tenant, sem acessar dados de outras corretoras.

### 23.2 Stack de IA

| Componente | Uso |
|---|---|
| LangChain superior a 1.0 | Orquestração de prompts, tools e chamadas ao modelo. |
| LangGraph | Fluxos controlados de agente, estado e roteamento. |
| OpenAI GPT-5.5-mini | Modelo principal de geração. |
| Celery | Execução assíncrona de resumos e tarefas longas. |
| PostgreSQL | Persistência de sessões, mensagens e resumos. |

### 23.3 Tipos de Agente

| Agente | Finalidade |
|---|---|
| `EntitySummaryAgent` | Resumir cliente, proposta, apólice, sinistro ou negociação. |
| `BrokerageChatAgent` | Responder perguntas do usuário sobre dados da corretora. |
| `ReportInsightAgent` | Gerar insights textuais para dashboard e relatórios. |

### 23.4 Resumos de Entidades

Entidades com botão `Resumir com IA`:

- Cliente.
- Proposta.
- Apólice.
- Sinistro.
- Negociação.

Regras:

- Executar via Celery.
- Buscar dados apenas pelo tenant.
- Montar contexto mínimo e suficiente.
- Gerar resposta em Markdown.
- Salvar em campo `ai_summary` da entidade.
- Registrar notificação para o usuário.

### 23.5 Tools por Tenant

Tools do agente devem receber `brokerage_id` e `user_id` no contexto de execução.

Tools sugeridas:

| Tool | Responsabilidade |
|---|---|
| `search_clients` | Buscar clientes do tenant. |
| `get_client_summary` | Retornar dados resumidos de um cliente do tenant. |
| `search_policies` | Buscar apólices do tenant. |
| `search_claims` | Buscar sinistros do tenant. |
| `search_proposals` | Buscar propostas do tenant. |
| `get_commission_report` | Consultar dados agregados de comissões do tenant. |
| `get_renewals` | Consultar apólices próximas do vencimento. |
| `get_pipeline_metrics` | Consultar métricas do CRM. |

### 23.6 Guardrails

- Não responder usando dados fora do tenant atual.
- Não inventar dados ausentes.
- Quando não houver dados suficientes, responder explicitamente que a informação não foi encontrada na corretora atual.
- Não expor IDs internos desnecessariamente ao usuário final.
- Não retornar arquivos sem passar por view protegida.
- Registrar logs operacionais sem incluir conteúdo sensível além do necessário.

### 23.7 Fluxo LangGraph Conceitual

```mermaid
flowchart TD
    A[Input do usuário] --> B[Load tenant context]
    B --> C[Classify intent]
    C -->|Consulta dados| D[Call tenant-safe tools]
    C -->|Resumo| E[Build entity context]
    C -->|Geral| F[Safe response]
    D --> G[Validate results]
    E --> G
    F --> H[Generate Markdown answer]
    G --> H
    H --> I[Persist message / summary]
```

### 23.8 Decisões Técnicas a Validar em IA

- Formato exato de streaming com templates Django.
- Persistência de estado LangGraph em PostgreSQL ou estrutura própria.
- Limites de contexto por entidade.
- Estratégia de truncamento e sumarização incremental.
- Política de retenção de mensagens do chat.

---

## 24. Chat com Agente de IA

### 24.1 Objetivo

Disponibilizar tela de chat no menu lateral, permitindo que usuários criem sessões salvas por usuário e façam perguntas operacionais sobre os dados da corretora.

### 24.2 Requisitos

- Tela dedicada no menu lateral.
- Lista de sessões do usuário.
- Criar nova sessão.
- Renomear sessão.
- Arquivar sessão.
- Exibir mensagens em ordem cronológica.
- Resposta com efeito stream.
- Resposta em Markdown.
- Renderização de Markdown como HTML no template.
- Tools com acesso somente aos dados do tenant.

### 24.3 Entidades

| Model | Campos principais |
|---|---|
| `AIAgentSession` | `brokerage`, `user`, `title`, `status`, `created_at`, `updated_at` |
| `AIAgentMessage` | `brokerage`, `session`, `role`, `content_markdown`, `created_at`, `updated_at` |

### 24.4 Interface

Componentes:

- Sidebar de sessões.
- Área principal de mensagens.
- Campo de input.
- Botão enviar.
- Indicador de streaming.
- Aviso de que o agente responde com base nos dados da corretora.

### 24.5 Segurança

- Sessões são por usuário e tenant.
- Mensagens devem possuir `brokerage` para reforço de isolamento.
- Tools nunca devem aceitar `brokerage_id` vindo do frontend.
- O backend injeta o tenant atual com base na autenticação.

---

## 25. Tasks Assíncronas com Celery

### 25.1 Objetivo

Executar em segundo plano processos pesados, demorados ou dependentes de serviços externos.

### 25.2 Configuração

- Celery como executor assíncrono.
- RabbitMQ como broker.
- Redis como result backend.
- `dj-celery-panel` para visualização das tasks no Admin Django.

### 25.3 Tasks Iniciais

| Task | Descrição |
|---|---|
| `summarize_client_task` | Gerar resumo de cliente com IA. |
| `summarize_proposal_task` | Gerar resumo de proposta com IA. |
| `summarize_policy_task` | Gerar resumo de apólice com IA. |
| `summarize_claim_task` | Gerar resumo de sinistro com IA. |
| `summarize_deal_task` | Gerar resumo de negociação com IA. |
| `generate_pdf_report_task` | Gerar relatório PDF. |
| `generate_csv_report_task` | Gerar relatório CSV. |
| `check_policy_renewals_task` | Identificar apólices próximas do vencimento. |
| `send_notification_task` | Criar ou despachar notificação interna. |

### 25.4 Regras Obrigatórias

- Tasks devem revalidar tenant.
- Tasks de Celery devem aguardar o banco no startup.
- `celery_worker` e `celery_beat` não devem rodar migrations.
- `celery_worker` e `celery_beat` não devem rodar `collectstatic`.
- Tasks devem atualizar status e criar notificação quando finalizadas.
- Tasks devem tratar falhas sem deixar registros permanentemente pendentes.

### 25.5 Filas Sugeridas

| Fila | Uso |
|---|---|
| `default` | Tarefas gerais. |
| `ai` | Resumos e chat assíncrono. |
| `reports` | PDF e CSV. |
| `maintenance` | Rotinas periódicas e renovações. |

---

## 26. Notificações na Interface

### 26.1 Objetivo

Informar o usuário sobre conclusão ou falha de tasks assíncronas, como resumos de IA e geração de relatórios.

### 26.2 Model `Notification`

Campos:

- `brokerage`.
- `user`.
- `title`.
- `message`.
- `status`: `unread`, `read`, `archived`.
- `level`: `info`, `success`, `warning`, `error`.
- `link_url`.
- `created_at`.
- `updated_at`.

### 26.3 Eventos que Geram Notificação

- Resumo de IA concluído.
- Resumo de IA com falha.
- Relatório PDF pronto.
- Relatório CSV pronto.
- Renovação próxima identificada.
- Erro operacional relevante.

### 26.4 Estratégia Inicial

- Polling periódico simples no frontend.
- Badge de notificações não lidas.
- Dropdown com últimas notificações.
- Link para entidade ou arquivo protegido.

**Decisão técnica a validar:** uso futuro de WebSocket/SSE para notificações em tempo real.

---

## 27. Landing Page, Cadastro, Login e Planos

### 27.1 Landing Page

A raiz do domínio `scsi.digital` deve exibir a landing page principal.

Conteúdo mínimo:

- Apresentação do SCSI.
- Benefícios do sistema.
- Recursos principais.
- Planos fictícios.
- Botão de login.
- Botão de criação de conta.
- Chamada para plano free.

### 27.2 Planos

| Plano | Status inicial | Botão |
|---|---|---|
| Free | Habilitado | Ativo |
| Pro | Em breve | Desabilitado |
| Business | Em breve | Desabilitado |
| Enterprise | Em breve | Desabilitado |

### 27.3 Cadastro

Campos obrigatórios:

- Nome do responsável.
- Email.
- Senha.
- Nome da corretora.
- CNPJ.
- Razão Social.
- Plano.

Regras:

- Apenas plano free pode ser selecionado inicialmente.
- Criar usuário como `owner` da corretora.
- Criar corretora ativa.
- Criar membership ativa.
- Criar dados iniciais como pipeline padrão.

### 27.4 Login

- Login por email e senha.
- Não exibir username.
- Usar autenticação nativa do Django.
- Redirecionar usuário autenticado para dashboard.

### 27.5 Recuperação de Senha

- Usar fluxo nativo do Django.
- Templates devem estar em português brasileiro.
- Emails devem usar informações do sistema em português.

---

## 28. Admin Django

### 28.1 Objetivo

O Admin Django deve permitir gestão interna e auditoria operacional das entidades do sistema.

### 28.2 Entidades no Admin

- Users.
- Brokerages.
- Memberships.
- Clients.
- Insurers.
- InsuranceLines.
- Coverages.
- Proposals.
- ProposalCoveredItems.
- Policies.
- PolicyCoveredItems.
- Claims.
- Endorsements.
- Renewals.
- Agents.
- Producers.
- Commissions.
- CommissionSplits.
- Pipelines.
- PipelineStages.
- Deals.
- Attachments.
- ReportExports.
- AIAgentSessions.
- AIAgentMessages.
- Notifications.

### 28.3 Filtros Obrigatórios

- Corretora.
- Status.
- Datas.
- Seguradora.
- Ramo.
- Agente.
- Produtor.
- Usuário.

### 28.4 Regras

- Admin deve respeitar tenant para usuários não globais.
- Superuser global pode visualizar tudo.
- Usuários staff vinculados a tenant só devem visualizar dados permitidos.
- Campos sensíveis devem ser readonly quando necessário.
- `brokerage` deve ser visível em list displays de entidades multi tenant.

---

## 29. Documentação com MKDocs

### 29.1 Objetivo

Manter documentação técnica e operacional na pasta `docs/`, com suporte a Mermaid.

### 29.2 Estrutura Recomendada

```text
docs/
  index.md
  architecture/
    overview.md
    multi-tenant.md
    docker-swarm.md
    security.md
  domain/
    clients.md
    proposals.md
    policies.md
    claims.md
    commissions.md
    crm.md
  ai/
    agents.md
    tools.md
    prompts.md
  deployment/
    local.md
    production.md
    backup.md
  operations/
    healthchecks.md
    troubleshooting.md
mkdocs.yml
```

### 29.3 Conteúdos Obrigatórios

- Arquitetura geral.
- Multi tenant.
- Modelagem de dados.
- Segurança e media protegida.
- IA com LangChain e LangGraph.
- Celery e filas.
- Deploy local.
- Deploy em Swarm.
- Backup e restore.
- Troubleshooting.

### 29.4 Mermaid

A documentação deve permitir diagramas Mermaid para:

- Arquitetura.
- ERD.
- Fluxos.
- Deploy.
- Redes Docker.

---

## 30. Dados Fakes e Demonstração

### 30.1 Objetivo

Criar dados fictícios para demonstração, desenvolvimento visual e validação de fluxos.

### 30.2 Cenários de Demonstração

| Cenário | Dados necessários |
|---|---|
| Corretora demo | Brokerage, owner, admin, manager. |
| Carteira de clientes | Clientes PF/PJ com documentos fictícios. |
| Seguradoras | Lista de seguradoras fictícias. |
| Ramos | Auto, vida, residencial, viagem, frota. |
| Propostas | Propostas em diferentes status. |
| Apólices | Apólices ativas, vencidas e a vencer. |
| Sinistros | Sinistros abertos, em análise e encerrados. |
| Comissões | Comissões estimadas, recebidas e pagas. |
| CRM | Pipeline com cards em todas as etapas. |
| IA | Entidades com e sem resumo. |
| Relatórios | Exports pendentes, concluídos e com falha. |

### 30.3 Regras

- Dados fake não devem usar documentos reais.
- Dados devem respeitar tenant.
- Dados devem cobrir múltiplos status.
- Dados devem permitir visualização do dashboard com métricas realistas.

---

## 31. Estrutura de Pastas Recomendada

```text
scsi_v1/
  .venv/
  accounts/
  ai_agents/
  attachments/
  base/
  brokerages/
  claims/
  commissions/
  core/
  clients/
  crm/
  dashboard/
  docs_portal/
  insurance_lines/
  insurers/
  notifications/
  policies/
  proposals/
  reports/
  docs/
  design_system/
    design-system.html
  media/
    protected/
  scripts/
    deploy.sh
    backup.sh
  static/
  templates/
  docker/
    entrypoint.sh
    wait_for_db.py
  manage.py
  requirements.txt
  Dockerfile
  docker-compose.yml
  docker-stack.yml
  mkdocs.yml
  .env.example
  .gitignore
```

### 31.1 Regras de Organização

- Apps Django devem ficar na raiz.
- `core` deve conter configurações principais, healthcheck, URLs globais e landing.
- `base` deve conter código compartilhado.
- Templates devem manter componentes reutilizáveis.
- `design_system/design-system.html` deve ser referência obrigatória para UI.
- `.env` deve estar no `.gitignore`.
- `requirements.txt` deve estar sempre atualizado.

---

## 32. Variáveis de Ambiente

### 32.1 Regras

- Usar `django-environ`.
- Separar `.env` de desenvolvimento e produção.
- `.env` não deve ser versionado.
- Produção deve preferir Docker Secrets para credenciais sensíveis.
- Scripts não devem usar `source` nem `.` para carregar `.env`.
- Scripts devem usar parser seguro de `KEY=VALUE`.

### 32.2 Exemplo `.env.example`

```env
DJANGO_ENV=development
DEBUG=True
SECRET_KEY=change-me
TIME_ZONE=America/Sao_Paulo

ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://localhost:8000

DATABASE_URL=postgres://scsi:scsi@postgresql:5432/scsi
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=amqp://guest:guest@rabbitmq:5672//
CELERY_RESULT_BACKEND=redis://redis:6379/1

OPENAI_API_KEY=change-me
OPENAI_MODEL=gpt-5.5-mini

EMAIL_HOST=localhost
EMAIL_PORT=1025
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=False
DEFAULT_FROM_EMAIL=no-reply@scsi.digital

MEDIA_ROOT=/app/media
STATIC_ROOT=/app/staticfiles
```

### 32.3 Produção

Exemplo correto:

```env
DJANGO_ENV=production
DEBUG=False
TIME_ZONE=America/Sao_Paulo

ALLOWED_HOSTS=scsi.digital,.scsi.digital,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=https://scsi.digital,https://*.scsi.digital

DATABASE_URL=postgres://scsi:${POSTGRES_PASSWORD}@postgresql:5432/scsi
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=amqp://scsi:${RABBITMQ_PASSWORD}@rabbitmq:5672//
CELERY_RESULT_BACKEND=redis://redis:6379/1

OPENAI_MODEL=gpt-5.5-mini
DEFAULT_FROM_EMAIL=no-reply@scsi.digital
```

### 32.4 Regras Críticas

- `ALLOWED_HOSTS` deve conter apenas hostnames, nunca URLs com `https://`.
- `CSRF_TRUSTED_ORIGINS` deve conter origens completas com esquema.
- Produção deve usar `DEBUG=False`.
- Padrão de `ALLOWED_HOSTS`: `scsi.digital,.scsi.digital,localhost,127.0.0.1`.
- Padrão de `CSRF_TRUSTED_ORIGINS`: `https://scsi.digital,https://*.scsi.digital`.

---

## 33. Docker Local com Docker Compose

### 33.1 Serviços Locais

O ambiente local deve usar Docker Compose com:

- `django_app`.
- `postgresql`.
- `celery_worker`.
- `celery_beat`.
- `rabbitmq`.
- `redis`.

Traefik pode ser opcional em desenvolvimento local, mas deve existir especificação para produção.

### 33.2 Exemplo Conceitual de `docker-compose.yml`

```yaml
services:
  django_app:
    build: .
    command: ./docker/entrypoint.sh web
    env_file:
      - .env
    ports:
      - '8000:8000'
    volumes:
      - .:/app
      - media_data:/app/media
    depends_on:
      - postgresql
      - rabbitmq
      - redis

  postgresql:
    image: postgres:16
    environment:
      POSTGRES_DB: scsi
      POSTGRES_USER: scsi
      POSTGRES_PASSWORD: scsi
    volumes:
      - postgres_data:/var/lib/postgresql/data

  rabbitmq:
    image: rabbitmq:3-management
    ports:
      - '15672:15672'

  redis:
    image: redis:7

  celery_worker:
    build: .
    command: ./docker/entrypoint.sh worker
    env_file:
      - .env
    depends_on:
      - postgresql
      - rabbitmq
      - redis

  celery_beat:
    build: .
    command: ./docker/entrypoint.sh beat
    env_file:
      - .env
    depends_on:
      - postgresql
      - rabbitmq
      - redis

volumes:
  postgres_data:
  media_data:
```

### 33.3 Healthcheck Local

Mesmo em desenvolvimento, preparar healthchecks equivalentes aos de produção:

- App: `GET /health/`.
- PostgreSQL: `pg_isready`.
- Redis: `redis-cli ping`.
- RabbitMQ: `rabbitmq-diagnostics check_port_connectivity`.

---

## 34. Docker Swarm em Produção

### 34.1 Estratégia

Produção deve usar Docker Swarm em VPS Ubuntu com deploy via:

```bash
docker stack deploy --with-registry-auth -c docker-stack.yml scsi_v1
```

Imagem oficial da aplicação:

```text
ghcr.io/pycodebr/scsi_v1
```

### 34.2 Serviços Obrigatórios

- `django_app`.
- `postgresql`.
- `celery_worker`.
- `celery_beat`.
- `rabbitmq`.
- `redis`.
- `traefik`.

### 34.3 Regras de Deploy

- `django_app` deve estar nas redes `traefik_public` e `scsi_v1_internal` e usar `scsi_v1_egress` para o chat com a OpenAI.
- `postgresql` deve estar apenas em `scsi_v1_internal`.
- `redis` deve estar apenas em `scsi_v1_internal`.
- `rabbitmq` deve estar apenas em `scsi_v1_internal`.
- `celery_worker` deve estar em `scsi_v1_internal` e `scsi_v1_egress`.
- `celery_beat` deve estar em `scsi_v1_internal` e `scsi_v1_egress`.
- `celery_worker` e `celery_beat` nunca devem se conectar à `traefik_public`.
- `traefik` deve estar em `traefik_public`.

### 34.4 Update Config

O serviço `django_app` deve usar:

```yaml
update_config:
  order: start-first
  failure_action: rollback
```

### 34.5 Restart Policy

Todos os serviços devem definir:

```yaml
restart_policy:
  condition: on-failure
  delay: 5s
  max_attempts: 3
  window: 120s
```

### 34.6 Resource Limits

Cada serviço deve ter `limits` e `reservations` de CPU e memória.

Exemplo:

```yaml
resources:
  limits:
    cpus: '0.75'
    memory: 768M
  reservations:
    cpus: '0.25'
    memory: 256M
```

---

## 35. Redes, Volumes e Secrets

### 35.1 Redes Obrigatórias

| Rede | Tipo | Uso |
|---|---|---|
| `traefik_public` | overlay externa attachable | Apenas serviços que recebem tráfego HTTP externo: app e Traefik. |
| `scsi_v1_internal` | overlay internal true | Comunicação interna entre app, db, redis, rabbitmq, celery_worker e celery_beat. |
| `scsi_v1_egress` | overlay com internet | Serviços que precisam acessar APIs externas, como celery_worker e celery_beat. |

### 35.2 Diagrama de Redes

```mermaid
flowchart LR
    Internet --> CF[Cloudflare]
    CF --> TP[traefik_public]
    TP --> T[traefik]
    TP --> APP[django_app]

    APP --> INT[scsi_v1_internal]
    APP --> EGRESS[scsi_v1_egress]
    INT --> DB[(postgresql)]
    INT --> REDIS[(redis)]
    INT --> RABBIT[(rabbitmq)]
    INT --> CW[celery_worker]
    INT --> CB[celery_beat]

    CW --> EGRESS
    CB --> EGRESS
    EGRESS --> OpenAI[OpenAI API]

    classDef forbidden fill:#ffdddd,stroke:#cc0000;
```

### 35.3 Volumes

| Volume | Uso |
|---|---|
| `postgres_data` | Dados do PostgreSQL. |
| `redis_data` | Dados persistentes do Redis, se habilitado. |
| `rabbitmq_data` | Dados do RabbitMQ. |
| `media_data` | Arquivos protegidos. |
| `static_data` | Arquivos estáticos no Compose local. No Swarm, cada réplica web coleta os estáticos no próprio filesystem. |
| `traefik_letsencrypt` | Certificados emitidos pelo Traefik. |

### 35.4 Secrets

Secrets obrigatórios ou recomendados:

| Secret | Uso |
|---|---|
| `CLOUDFLARE_DNS_API_TOKEN` | Token DNS-01 Cloudflare para Traefik. |
| `DJANGO_SECRET_KEY` | Secret key do Django. |
| `POSTGRES_PASSWORD` | Senha do PostgreSQL. |
| `RABBITMQ_PASSWORD` | Senha do RabbitMQ. |
| `OPENAI_API_KEY` | Chave da OpenAI. |
| `EMAIL_HOST_PASSWORD` | Senha SMTP, quando houver. |

### 35.5 Regra Crítica de Token Cloudflare

O token Cloudflare deve ser armazenado como Docker Secret:

```bash
printf 'TOKEN_AQUI' | docker secret create CLOUDFLARE_DNS_API_TOKEN -
```

O Traefik deve ler via:

```text
CF_DNS_API_TOKEN_FILE=/run/secrets/CLOUDFLARE_DNS_API_TOKEN
```

---

## 36. Traefik, Cloudflare e TLS Wildcard

### 36.1 Domínio

Domínio de produção:

```text
scsi.digital
```

Certificados necessários:

- `scsi.digital`.
- `*.scsi.digital`.

### 36.2 TLS Wildcard

O Traefik deve emitir certificado TLS wildcard usando Let's Encrypt com challenge DNS-01 via Cloudflare.

Regra crítica:

- Usar `dnschallenge`.
- Não usar `tlschallenge` e `dnschallenge` ao mesmo tempo.

### 36.3 Configuração Conceitual do Traefik

```yaml
command:
  - '--providers.swarm=true'
  - '--providers.swarm.exposedbydefault=false'
  - '--providers.swarm.network=traefik_public'
  - '--entrypoints.web.address=:80'
  - '--entrypoints.websecure.address=:443'
  - '--entrypoints.web.http.redirections.entrypoint.to=websecure'
  - '--entrypoints.web.http.redirections.entrypoint.scheme=https'
  - '--certificatesresolvers.letsencrypt.acme.email=admin@scsi.digital'
  - '--certificatesresolvers.letsencrypt.acme.storage=/letsencrypt/acme.json'
  - '--certificatesresolvers.letsencrypt.acme.dnschallenge=true'
  - '--certificatesresolvers.letsencrypt.acme.dnschallenge.provider=cloudflare'
```

### 36.4 Labels do App em `deploy.labels`

```yaml
labels:
  - 'traefik.enable=true'
  - 'traefik.http.routers.scsi.rule=Host(`scsi.digital`) || HostRegexp(`^[a-z0-9-]+\.scsi\.digital$$`)'
  - 'traefik.http.routers.scsi.entrypoints=websecure'
  - 'traefik.http.routers.scsi.tls=true'
  - 'traefik.http.routers.scsi.tls.certresolver=letsencrypt'
  - 'traefik.http.routers.scsi.tls.domains[0].main=scsi.digital'
  - 'traefik.http.routers.scsi.tls.domains[0].sans=*.scsi.digital'
  - 'traefik.http.services.scsi.loadbalancer.server.port=8000'
```

### 36.5 Cloudflare Trusted IPs

O Traefik deve confiar nas faixas de IP da Cloudflare em `forwardedHeaders.trustedIPs`.

**Decisão técnica a validar:** lista final e atualizada de IPs da Cloudflare deve ser conferida antes do deploy, pois pode mudar.

### 36.6 Django atrás do Traefik

Configurações obrigatórias:

```python
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_REDIRECT_EXEMPT = [r'^health/$']
```

O redirecionamento HTTP para HTTPS deve ser feito pelo Traefik.

---

## 37. Healthchecks, Entrypoints e Migrações Seguras

### 37.1 Healthcheck `/health/`

O app Django deve expor:

```text
GET /health/
```

Regras:

- Retornar HTTP 200.
- Não acessar banco.
- Não exigir autenticação.
- Ser isento de redirect HTTPS no Django.

Resposta sugerida:

```json
{"status":"ok"}
```

### 37.2 Healthchecks por Serviço

| Serviço | Healthcheck |
|---|---|
| `django_app` | HTTP GET `/health/`. |
| `postgresql` | `pg_isready`. |
| `redis` | `redis-cli ping`. |
| `rabbitmq` | `rabbitmq-diagnostics check_port_connectivity`. |
| `celery_worker` | Celery inspect ping ou verificação de processo. |
| `celery_beat` | Verificação de processo. |
| `traefik` | Endpoint ping do Traefik, se habilitado. |

### 37.3 Startup no Swarm

Como Docker Swarm ignora `depends_on` em runtime, os serviços devem usar:

- Healthchecks.
- `start_period` adequado.
- `wait_for_db` no entrypoint.
- Retry controlado para dependências.

### 37.4 Entrypoint do App

O entrypoint do app deve:

1. Aguardar PostgreSQL.
2. Aplicar migrations com advisory lock PostgreSQL.
3. Rodar `collectstatic --clear`.
4. Iniciar servidor web.

### 37.5 Entrypoint do Celery

O entrypoint dos serviços Celery deve:

1. Aguardar PostgreSQL.
2. Aguardar RabbitMQ, quando necessário.
3. Aguardar Redis, quando necessário.
4. Iniciar worker ou beat.
5. Não executar migrations.
6. Não executar collectstatic.

### 37.6 Advisory Lock para Migrations

Objetivo:

- Evitar que múltiplas réplicas executem migrations ao mesmo tempo.

Estratégia conceitual:

```python
SELECT pg_advisory_lock(987654321);
-- executar migrations
SELECT pg_advisory_unlock(987654321);
```

**Decisão técnica a validar:** implementar advisory lock em management command próprio ou script Python de entrypoint.

---

## 38. Scripts de Deploy e Backup

### 38.1 `scripts/deploy.sh`

O script deve ser executado na VPS.

Responsabilidades obrigatórias:

- Carregar `.env` com parser seguro de `KEY=VALUE`.
- Não usar `source` nem `.`.
- Validar Docker ativo.
- Validar Swarm ativo.
- Validar secret `CLOUDFLARE_DNS_API_TOKEN`.
- Validar redes overlay `traefik_public` e `scsi_v1_egress`.
- Validar `DEBUG=False`.
- Validar `localhost` em `ALLOWED_HOSTS`.
- Executar `git pull`.
- Fazer build da imagem.
- Fazer push para GHCR.
- Executar `docker stack deploy --with-registry-auth`.
- Garantir o rollout de `django_app`, `celery_worker` e `celery_beat`, forçando a atualização nos serviços cujas tarefas não foram substituídas pelo Swarm.
- Aceitar `--skip-build` para redeploy sem rebuild.

### 38.2 Parser Seguro de `.env`

Comportamento esperado:

- Ignorar linhas vazias.
- Ignorar comentários.
- Aceitar apenas padrão `KEY=VALUE`.
- Não executar comandos.
- Não avaliar shell expansion.

### 38.3 Fluxo do Deploy

```mermaid
flowchart TD
    A[Executar scripts/deploy.sh] --> B[Parse seguro do .env]
    B --> C[Validar Docker e Swarm]
    C --> D[Validar secrets e redes]
    D --> E[Validar DEBUG=False e ALLOWED_HOSTS]
    E --> F[git pull]
    F --> G{--skip-build?}
    G -->|Não| H[docker build]
    H --> I[docker push GHCR]
    G -->|Sim| J[Usar imagem existente]
    I --> K[docker stack deploy]
    J --> K
    K --> L[Forçar rollout]
    L --> M[Verificar serviços]
```

### 38.4 `scripts/backup.sh`

Responsabilidades:

- Backup do PostgreSQL com `pg_dump`.
- Backup de media protegida.
- Compactação dos arquivos.
- Rotação por tempo.
- Logs simples de execução.
- Não expor senhas em texto claro.
- Permitir diretório de destino configurável.

### 38.5 Estratégia de Retenção

Sugestão inicial:

- Backups diários por 7 dias.
- Backups semanais por 4 semanas.
- Backups mensais por 3 meses.

**Decisão técnica a validar:** política final de retenção conforme capacidade da VPS.

---

## 39. Guia Completo de Deploy em VPS Ubuntu do Zero

### 39.1 Atualização Inicial do Sistema

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y ca-certificates curl gnupg git ufw
```

### 39.2 Instalação do Docker

```bash
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Observação operacional: o comando acima usa `. /etc/os-release`, que é parte do procedimento oficial comum para detectar a versão do Ubuntu. A restrição de não usar `source` nem `.` aplica-se aos scripts próprios de carregamento de `.env` do projeto.

### 39.3 Habilitação e Verificação do Docker

```bash
sudo systemctl enable docker
sudo systemctl start docker
sudo systemctl status docker --no-pager

docker version
```

Se o usuário atual precisar executar Docker sem `sudo`:

```bash
sudo usermod -aG docker $USER
newgrp docker
```

### 39.4 Login no GHCR

```bash
echo 'GHCR_TOKEN_AQUI' | docker login ghcr.io -u USERNAME_AQUI --password-stdin
```

O token deve possuir permissão para publicar e baixar a imagem `ghcr.io/pycodebr/scsi_v1`.

### 39.5 Inicialização do Docker Swarm

```bash
docker swarm init
```

Em VPS com múltiplos IPs, informar o IP público ou privado adequado:

```bash
docker swarm init --advertise-addr IP_DA_VPS
```

Verificar:

```bash
docker node ls
```

### 39.6 Criação das Redes Overlay

Criar rede pública do Traefik:

```bash
docker network create \
  --driver=overlay \
  --attachable \
  traefik_public
```

A rede interna `scsi_v1_internal` é criada automaticamente ao implantar a stack `scsi_v1`, com `internal: true`.

Criar rede de egress com acesso à internet:

```bash
docker network create \
  --driver=overlay \
  --attachable \
  scsi_v1_egress
```

Verificar:

```bash
docker network ls
```

### 39.7 Cloudflare DNS-01

Para emitir wildcard TLS, criar token na Cloudflare com permissão mínima:

1. Acessar Cloudflare.
2. Abrir a zona `scsi.digital`.
3. Criar API Token customizado.
4. Conceder as permissões `Zone > Zone > Read` e `Zone > DNS > Edit` para a zona `scsi.digital`.
5. Copiar o token uma única vez.
6. Armazenar como Docker Secret.

### 39.8 Criar Secret Cloudflare

```bash
printf 'TOKEN_CLOUDFLARE_AQUI' | docker secret create CLOUDFLARE_DNS_API_TOKEN -
```

Verificar:

```bash
docker secret ls
```

### 39.9 Criar Demais Secrets Sensíveis

```bash
printf 'DJANGO_SECRET_AQUI' | docker secret create DJANGO_SECRET_KEY -
printf 'POSTGRES_PASSWORD_AQUI' | docker secret create POSTGRES_PASSWORD -
printf 'RABBITMQ_PASSWORD_AQUI' | docker secret create RABBITMQ_PASSWORD -
printf 'OPENAI_API_KEY_AQUI' | docker secret create OPENAI_API_KEY -
```

Quando SMTP for usado:

```bash
printf 'EMAIL_PASSWORD_AQUI' | docker secret create EMAIL_HOST_PASSWORD -
```

### 39.10 Clonar Repositório

```bash
git clone REPOSITORY_URL_AQUI scsi_v1
cd scsi_v1
```

### 39.11 Configurar `.env` de Produção

O deploy manual com `docker stack deploy` usa as variáveis exportadas no shell e as configurações de `docker-stack.yml`. O arquivo `.env` abaixo destina-se ao fluxo automatizado descrito na seção 38.

Criar `.env` na raiz da VPS/projeto, sem versionar:

```bash
nano .env
```

Exemplo mínimo:

```env
DJANGO_ENV=production
DEBUG=False
TIME_ZONE=America/Sao_Paulo

ALLOWED_HOSTS=scsi.digital,.scsi.digital,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=https://scsi.digital,https://*.scsi.digital

OPENAI_MODEL=gpt-5.5-mini
DEFAULT_FROM_EMAIL=no-reply@scsi.digital
```

### 39.12 Verificações Obrigatórias

Validar `DEBUG=False`:

```bash
grep '^DEBUG=False$' .env
```

Validar `ALLOWED_HOSTS` correto:

```bash
grep '^ALLOWED_HOSTS=scsi.digital,.scsi.digital,localhost,127.0.0.1$' .env
```

Validar `CSRF_TRUSTED_ORIGINS` correto:

```bash
grep '^CSRF_TRUSTED_ORIGINS=https://scsi.digital,https://*.scsi.digital$' .env
```

### 39.13 Build e Push Manual da Imagem

```bash
export SCSI_IMAGE_TAG="$(git rev-parse --short=12 HEAD)"
docker build -t "ghcr.io/pycodebr/scsi_v1:$SCSI_IMAGE_TAG" .
docker push "ghcr.io/pycodebr/scsi_v1:$SCSI_IMAGE_TAG"
```

### 39.14 Deploy do Stack

```bash
docker stack config -c docker-stack.yml
docker stack deploy --detach=false --with-registry-auth -c docker-stack.yml scsi_v1
```

### 39.15 Verificar Serviços

```bash
docker service ls
docker stack ps scsi_v1
```

### 39.16 Verificar Logs do Traefik

```bash
docker service logs -f scsi_v1_traefik
```

Verificar nos logs:

- Challenge DNS-01 iniciado.
- Certificado para `scsi.digital`.
- Certificado para `*.scsi.digital`.
- Ausência de erro de token Cloudflare.

### 39.17 Verificar App

```bash
curl -I https://scsi.digital/health/
```

Resultado esperado:

```text
HTTP/2 200
```

### 39.18 Uso do Script `deploy.sh`

Deploy completo:

```bash
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

Redeploy sem rebuild:

```bash
./scripts/deploy.sh --skip-build
```

### 39.19 Backup

Executar backup:

```bash
chmod +x scripts/backup.sh
./scripts/backup.sh
```

Agendar via cron, caso validado:

```bash
crontab -e
```

Exemplo diário às 03:00:

```cron
0 3 * * * /caminho/scsi_v1/scripts/backup.sh >> /var/log/scsi_backup.log 2>&1
```

---

## 40. Plano de Sprints com Checklist

### Sprint 1 — Base do Projeto Django

Objetivo: criar fundação técnica do projeto.

- [X] Criar projeto Django com app principal `core`.
- [X] Criar app compartilhado `base`.
- [X] Configurar `.venv` na raiz.
- [X] Criar `requirements.txt` inicial.
- [X] Configurar `settings.py` único.
- [X] Configurar `django-environ`.
- [X] Configurar timezone `America/Sao_Paulo`.
- [X] Criar rota `/health/` sem acesso ao banco.
- [X] Configurar templates base respeitando `@design_system/design-system.html`.

### Sprint 2 — Autenticação e Tenant

Objetivo: implementar usuário, corretora e isolamento base.

- [X] Criar custom model `User` com login por email.
- [X] Criar model `Brokerage`.
- [X] Criar model `BrokerageMembership`.
- [X] Criar papéis `owner`, `admin`, `manager`, `agent`, `producer`, `operator` e `viewer`.
- [X] Implementar `CurrentTenantMiddleware`.
- [X] Criar `TenantOwnedModel` no app `base`.
- [X] Criar `TenantManager` e `TenantQuerySet`.
- [X] Bloquear rotas privadas sem autenticação.

### Sprint 3 — Landing, Cadastro e Login

Objetivo: permitir entrada inicial no produto.

- [X] Criar landing page em `/`.
- [X] Criar seção de planos fictícios.
- [X] Habilitar apenas plano free.
- [X] Desabilitar botões dos planos pagos com texto `em breve`.
- [X] Criar tela de cadastro de conta.
- [X] Criar fluxo que cadastra usuário owner e corretora.
- [X] Criar login por email.
- [X] Configurar recuperação de senha nativa do Django.

### Sprint 4 — Cadastros Base

Objetivo: implementar entidades fundamentais.

- [X] Criar model `Client` com vínculo obrigatório ao tenant.
- [X] Criar CRUD de clientes com Class Based Views.
- [X] Criar model `Insurer` com vínculo obrigatório ao tenant.
- [X] Criar CRUD de seguradoras com Class Based Views.
- [X] Criar model `InsuranceLine` com vínculo obrigatório ao tenant.
- [X] Criar CRUD de ramos de seguro.
- [X] Criar model `Coverage` com vínculo obrigatório ao tenant.
- [X] Criar CRUD de coberturas.

### Sprint 5 — Propostas e Itens Cobertos

Objetivo: criar fluxo de propostas.

- [X] Criar model `Proposal` com vínculo obrigatório ao tenant.
- [X] Criar model `ProposalCoveredItem` com vínculo obrigatório ao tenant.
- [X] Criar listagem de propostas com filtros.
- [X] Criar formulário de proposta.
- [X] Criar detalhe de proposta.
- [X] Permitir múltiplos itens cobertos na proposta.
- [X] Validar que cliente, seguradora e ramo pertencem ao tenant atual.

### Sprint 6 — Apólices e Geração a partir de Proposta

Objetivo: converter propostas aprovadas em apólices.

- [X] Criar model `Policy` com vínculo obrigatório ao tenant.
- [X] Criar model `PolicyCoveredItem` com vínculo obrigatório ao tenant.
- [X] Criar service `generate_policy_from_proposal`.
- [X] Criar botão `Gerar apólice` no detalhe da proposta.
- [X] Bloquear geração duplicada de apólice.
- [X] Copiar dados principais da proposta para a apólice.
- [X] Copiar itens cobertos da proposta para a apólice.
- [X] Atualizar status da proposta para `converted`.

### Sprint 7 — Sinistros, Endossos e Renovações

Objetivo: completar ciclo operacional de apólices.

- [X] Criar model `Claim` com vínculo obrigatório ao tenant.
- [X] Exigir vínculo do sinistro com `PolicyCoveredItem`.
- [X] Criar CRUD de sinistros.
- [X] Validar que item coberto pertence à apólice e ao tenant.
- [X] Criar model `Endorsement`.
- [X] Criar CRUD de endossos.
- [X] Criar model `Renewal`.
- [X] Criar tela de renovações.

### Sprint 8 — Anexos e Media Protegiday

Objetivo: implementar upload e download seguro.

- [X] Criar model `Attachment` com vínculo obrigatório ao tenant.
- [X] Criar upload para clientes.
- [X] Criar upload para propostas.
- [X] Criar upload para apólices.
- [X] Criar upload para sinistros.
- [X] Criar view protegida de download.
- [X] Validar permissão por tenant antes de servir arquivo.
- [X] Remover qualquer exposição pública direta de media sensível.

### Sprint 9 — CRM, Pipeline e Kanban

Objetivo: implementar gestão comercial visual.

- [X] Criar model `Pipeline` com vínculo obrigatório ao tenant.
- [X] Criar model `PipelineStage` com cor e posição.
- [X] Criar model `Deal` com vínculo obrigatório ao tenant.
- [X] Criar pipeline padrão ao cadastrar corretora.
- [X] Criar tela CRM em grid.
- [X] Criar tela CRM em kanban.
- [X] Implementar movimentação de cards entre etapas.
- [X] Persistir mudança de etapa respeitando tenant.

### Sprint 10 — Agentes, Produtores e Comissões

Objetivo: implementar cálculo financeiro operacional.

- [X] Criar model `Agent`.
- [X] Criar model `Producer`.
- [X] Permitir produtor vinculado a agente ou diretamente à corretora.
- [X] Criar model `Commission`.
- [X] Criar model `CommissionSplit`.
- [X] Implementar cálculo de comissão bruta.
- [X] Implementar cálculo de repasses.
- [X] Validar que repasses não excedem comissão bruta.

### Sprint 11 — Dashboard

Objetivo: entregar visão geral da corretora.

- [X] Criar app `dashboard`.
- [X] Criar cards de métricas principais.
- [X] Criar gráfico de propostas por status.
- [X] Criar gráfico de apólices por ramo.
- [X] Criar gráfico de funil de negociações/leads.
- [X] Criar métricas de comissões e repasses.
- [X] Criar lista de apólices a vencer.
- [X] Filtrar todas as métricas por tenant.

### Sprint 12 — Relatórios PDF/CSV

Objetivo: disponibilizar relatórios exportáveis.

- [X] Criar app `reports`.
- [X] Criar model `ReportExport`.
- [X] Criar menu de relatórios.
- [X] Criar filtros padrão por período e status.
- [X] Implementar exportação CSV.
- [X] Implementar exportação PDF com ReportLab.
- [X] Salvar relatórios em media protegida.
- [X] Criar notificação ao finalizar exportação.

### Sprint 13 — Celery, RabbitMQ e Redis

Objetivo: estruturar execução assíncrona.

- [X] Configurar Celery no Django.
- [X] Configurar RabbitMQ como broker.
- [X] Configurar Redis como result backend.
- [X] Configurar Redis como cache da aplicação.
- [X] Instalar e configurar `dj-celery-panel`.
- [X] Criar fila `ai`.
- [X] Criar fila `reports`.
- [X] Criar task de exemplo com notificação.

### Sprint 14 — IA para Resumos

Objetivo: implementar resumos por entidade.

- [X] Configurar LangChain superior a 1.0.
- [X] Configurar LangGraph.
- [X] Configurar OpenAI com modelo `gpt-5.5-mini`.
- [X] Criar `EntitySummaryAgent`.
- [X] Criar task `summarize_client_task`.
- [X] Criar task `summarize_proposal_task`.
- [X] Criar task `summarize_policy_task`.
- [X] Criar task `summarize_claim_task`.
- [X] Salvar resumo em campo `ai_summary`.
- [X] Criar notificação ao finalizar resumo.

### Sprint 15 — Chat com Agente de IA

Objetivo: criar chat operacional com dados do tenant.

- [X] Criar model `AIAgentSession`.
- [X] Criar model `AIAgentMessage`.
- [X] Criar tela de chat no menu lateral.
- [X] Criar lista de sessões por usuário.
- [X] Criar envio de mensagem.
- [X] Implementar tools tenant-safe.
- [X] Implementar resposta em Markdown.
- [X] Implementar renderização de Markdown como HTML.
- [X] Implementar efeito stream na interface.

### Sprint 16 — Notificações

Objetivo: informar conclusão de tarefas assíncronas.

- [X] Criar app `notifications`.
- [X] Criar model `Notification`.
- [X] Criar badge de notificações não lidas.
- [X] Criar dropdown de notificações.
- [X] Criar polling periódico.
- [X] Marcar notificação como lida.
- [X] Vincular notificações a relatórios e resumos de IA.

### Sprint 17 — Admin Django

Objetivo: preparar administração interna.

- [X] Registrar todas as entidades principais no Admin Django.
- [X] Adicionar filtros por tenant.
- [X] Adicionar filtros por status e datas.
- [X] Adicionar busca por nomes e documentos.
- [X] Exibir coluna `brokerage` em entidades sensíveis.
- [X] Restringir querysets do admin para staff não global.

### Sprint 18 — Documentação MKDocs

Objetivo: documentar arquitetura e operação.

- [X] Criar pasta `docs/`.
- [X] Criar `mkdocs.yml`.
- [X] Configurar suporte a Mermaid.
- [X] Documentar arquitetura geral.
- [X] Documentar multi tenant.
- [X] Documentar deploy local.
- [X] Documentar deploy Swarm.
- [X] Documentar backup e restore.

### Sprint 19 — Docker Local

Objetivo: padronizar ambiente local.

- [X] Criar `Dockerfile`.
- [X] Criar `docker-compose.yml`.
- [X] Configurar serviço `django_app`.
- [X] Configurar serviço `postgresql`.
- [X] Configurar serviço `rabbitmq`.
- [X] Configurar serviço `redis`.
- [X] Configurar serviço `celery_worker`.
- [X] Configurar serviço `celery_beat`.
- [X] Criar volumes locais.

### Sprint 20 — Docker Swarm e Traefik

Objetivo: preparar produção.

- [X] Criar `docker-stack.yml`.
- [X] Configurar serviço `traefik`.
- [X] Configurar TLS wildcard DNS-01 via Cloudflare.
- [X] Configurar rede `traefik_public`.
- [X] Configurar rede `scsi_v1_internal` com `internal: true`.
- [X] Configurar rede `scsi_v1_egress`.
- [X] Garantir que `celery_worker` não usa `traefik_public`.
- [X] Garantir que `celery_beat` não usa `traefik_public`.

### Sprint 21 — Entrypoints, Healthchecks e Deploy Scripts

Objetivo: tornar produção resiliente.

- [X] Criar `docker/entrypoint.sh`.
- [X] Criar `docker/wait_for_db.py`.
- [X] Implementar migrations com advisory lock.
- [X] Rodar `collectstatic --clear` apenas no app.
- [X] Configurar healthcheck do app em `/health/`.
- [X] Configurar healthcheck do PostgreSQL com `pg_isready`.
- [X] Configurar healthcheck do Redis com `redis-cli ping`.
- [X] Configurar healthcheck do RabbitMQ.
- [X] Criar `scripts/deploy.sh`.
- [X] Criar `scripts/backup.sh`.

### Sprint 22 — Dados Fake e Aceite Final

Objetivo: validar produto demonstrável.

- [X] Criar comando para gerar dados fake por tenant.
- [X] Criar corretora demo.
- [X] Criar clientes fake.
- [X] Criar propostas em múltiplos status.
- [X] Criar apólices ativas e a vencer.
- [X] Criar sinistros em múltiplos status.
- [X] Criar comissões e repasses fake.
- [ ] Validar dashboard com dados fake.
- [ ] Validar isolamento de tenant manualmente.
- [ ] Validar geração de relatório PDF e CSV.
- [ ] Validar resumo com IA.
- [ ] Validar chat com IA restrito ao tenant.

---

## 41. Critérios de Aceite

### 41.1 Produto

- O sistema permite criar uma conta free com corretora, CNPJ e razão social.
- O usuário owner consegue acessar o dashboard após cadastro.
- O login usa email como identificador principal.
- A recuperação de senha usa fluxo nativo do Django.
- Rotas privadas exigem autenticação.
- A interface respeita `@design_system/design-system.html`.

### 41.2 Multi Tenant

- Todo model sensível possui `brokerage` direto ou regra equivalente validável.
- Querysets de views privadas filtram por tenant.
- Services recebem `brokerage` explicitamente.
- Tasks Celery revalidam `brokerage_id`.
- Tools de IA retornam apenas dados do tenant atual.
- Um usuário de uma corretora não consegue acessar dados de outra por URL, ID ou arquivo.

### 41.3 Domínio de Seguros

- Clientes podem ser cadastrados.
- Seguradoras podem ser cadastradas.
- Ramos de seguro podem ser cadastrados.
- Propostas podem ter múltiplos itens cobertos.
- O botão `Gerar apólice` cria apólice a partir da proposta.
- Apólices podem ter múltiplos itens cobertos.
- Sinistro exige vínculo com item coberto de apólice.
- Endossos podem ser registrados em apólices.
- Renovações podem ser acompanhadas.

### 41.4 CRM e Dashboard

- CRM possui visualização em grid.
- CRM possui visualização em kanban.
- Pipeline pode ter etapas personalizadas.
- Cards podem ser movidos entre etapas.
- Dashboard exibe métricas, gráficos e funil.
- Métricas são filtradas por tenant.

### 41.5 Comissões e Relatórios

- Agentes podem ser cadastrados.
- Produtores podem ser vinculados a agentes ou à corretora.
- Comissão bruta pode ser calculada.
- Repasses não excedem comissão bruta.
- Relatórios de comissão e repasse são gerados.
- Relatórios PDF e CSV são exportados via Celery.
- Arquivos de relatório são protegidos por permissão.

### 41.6 IA

- Botão `Resumir com IA` existe nas entidades aplicáveis.
- Resumo roda via Celery.
- Resultado é salvo em `ai_summary`.
- Usuário recebe notificação ao finalizar.
- Chat permite sessões salvas por usuário.
- Chat responde em Markdown.
- Template renderiza Markdown como HTML.
- Agente não responde com dados fora do tenant.

### 41.7 Infraestrutura

- Docker Compose local sobe os serviços obrigatórios.
- Swarm possui serviços `django_app`, `postgresql`, `celery_worker`, `celery_beat`, `rabbitmq`, `redis` e `traefik`.
- Redes seguem a separação exigida.
- `celery_worker` não está conectado à `traefik_public`.
- `celery_beat` não está conectado à `traefik_public`.
- Traefik emite wildcard TLS via DNS-01 Cloudflare.
- Token Cloudflare está em Docker Secret.
- `/health/` retorna 200 sem banco e sem autenticação.
- App executa migrations com advisory lock.
- App executa `collectstatic --clear`.
- Celery não executa migrations nem collectstatic.
- `scripts/deploy.sh` valida condições críticas e executa deploy.
- `scripts/backup.sh` gera backup do PostgreSQL e media com rotação.

---

## 42. Riscos Técnicos e Mitigações

| Risco | Impacto | Mitigação |
|---|---|---|
| Vazamento entre tenants | Crítico | Managers, middleware, services, permissões e validação por objeto. |
| Arquivos expostos publicamente | Crítico | Media protegida por view autenticada e validação de tenant. |
| Tasks acessando dados de outro tenant | Crítico | Passar `brokerage_id`, revalidar querysets e negar se não encontrado. |
| IA inventar dados | Alto | Prompt com guardrails, tools tenant-safe e resposta explícita quando dado não existir. |
| IA acessar dados indevidos | Crítico | Backend injeta tenant; tools não aceitam tenant do frontend. |
| Crash-loop no Swarm | Alto | Healthchecks, wait_for_db e start_period adequado. |
| Migrations concorrentes | Alto | Advisory lock PostgreSQL. |
| Certificado wildcard falhar | Alto | Validar token Cloudflare, DNS-01 e logs do Traefik. |
| ALLOWED_HOSTS incorreto | Médio | Validação em `deploy.sh`. |
| DEBUG=True em produção | Crítico | Validação obrigatória em `deploy.sh`. |
| Uso incorreto de redes Docker | Alto | Checklist de redes e validação de stack. |
| Relatórios pesados bloquearem web | Médio | Execução via Celery. |
| Crescimento de media na VPS | Médio | Backup, rotação e monitoramento de disco. |
| Versões futuras incompatíveis | Médio | Registrar versões exatas em decisões técnicas a validar. |

---

## 43. Decisões Técnicas a Validar

- Decisão técnica a validar: versão exata de Python superior a 3.13 disponível e suportada no ambiente de produção.
- Decisão técnica a validar: versão exata de Django superior a 6.0 e compatibilidade com bibliotecas obrigatórias.
- Decisão técnica a validar: compatibilidade de `dj-celery-panel` com a versão final do Django.
- Decisão técnica a validar: versão exata de LangChain superior a 1.0 e APIs estáveis para tools.
- Decisão técnica a validar: estratégia final de streaming do chat com templates Django.
- Decisão técnica a validar: persistência de estado do LangGraph em PostgreSQL ou modelo próprio.
- Decisão técnica a validar: limites de contexto para resumos de IA.
- Decisão técnica a validar: limites de tamanho e tipos de arquivos permitidos em anexos.
- Decisão técnica a validar: uso de soft delete no MVP.
- Decisão técnica a validar: política final de retenção de backups conforme armazenamento da VPS.
- Decisão técnica a validar: lista atualizada de IPs da Cloudflare para `forwardedHeaders.trustedIPs`.
- Decisão técnica a validar: estratégia de envio de email em produção, incluindo provedor SMTP.
- Decisão técnica a validar: quantidade inicial de réplicas do `django_app` conforme recursos da VPS.
- Decisão técnica a validar: limites de CPU e memória finais por serviço.
- Decisão técnica a validar: estratégia futura para billing real de planos pagos.
- Decisão técnica a validar: uso futuro de WebSocket/SSE para notificações em tempo real.
- Decisão técnica a validar: política de auditoria detalhada para alterações críticas.
- Decisão técnica a validar: formato final do número de apólice quando não vier de seguradora externa.

---

## 44. Glossário

| Termo | Definição |
|---|---|
| SCSI | Sistema de Gestão para Corretora de Seguros Inteligente. |
| SaaS | Software como serviço acessado via web. |
| Tenant | Unidade lógica isolada do sistema; neste projeto, uma corretora. |
| Brokerage | Model que representa a corretora. |
| Multi tenant compartilhado | Arquitetura em que múltiplos tenants usam as mesmas tabelas, com isolamento lógico por campos e permissões. |
| Cliente | Pessoa física ou jurídica atendida pela corretora. |
| Seguradora | Empresa que emite ou administra seguros. |
| Ramo de seguro | Categoria do seguro, como auto, vida, residencial, frota ou viagem. |
| Proposta | Oferta/cotação de seguro antes da emissão da apólice. |
| Apólice | Contrato de seguro efetivado. |
| Item coberto | Bem, pessoa ou objeto protegido por proposta ou apólice. |
| Sinistro | Evento de perda/dano coberto por uma apólice. |
| Endosso | Alteração formal de uma apólice. |
| Renovação | Processo de continuidade de uma apólice próxima do vencimento. |
| Agente | Parceiro comercial que vende seguros para a corretora. |
| Produtor | Corretor final que atende clientes e produz vendas. |
| Comissão | Valor pago pela seguradora à corretora. |
| Repasse | Parte da comissão distribuída a agentes e produtores. |
| CRM | Gestão de relacionamento e oportunidades comerciais. |
| Pipeline | Conjunto de etapas do funil comercial. |
| Kanban | Visualização em colunas com cards arrastáveis. |
| Celery | Sistema de tarefas assíncronas em Python. |
| RabbitMQ | Broker de mensagens usado pelo Celery. |
| Redis | Banco em memória usado como cache e result backend. |
| Traefik | Proxy reverso/load balancer usado para entrada HTTP/HTTPS. |
| Docker Swarm | Orquestrador nativo do Docker usado em produção. |
| GHCR | GitHub Container Registry. |
| DNS-01 | Challenge de validação DNS para emissão de certificado TLS. |
| Wildcard TLS | Certificado válido para domínio principal e subdomínios. |
| Media protegida | Arquivos que exigem autenticação e autorização antes do acesso. |
| LangChain | Framework para criação de fluxos com modelos de linguagem e tools. |
| LangGraph | Framework para orquestração de agentes com grafos e estado. |
| Markdown | Formato textual usado nas respostas da IA e documentação. |
| MKDocs | Ferramenta para documentação estática em Markdown. |
