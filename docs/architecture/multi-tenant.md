# Arquitetura multi-tenant

O SCSI usa **banco e schema compartilhados**. `Brokerage` representa o tenant e models sensiveis herdam de `TenantOwnedModel`, que adiciona a FK obrigatoria `brokerage`, timestamps e o manager tenant-aware.

## Resolucao do tenant

```mermaid
flowchart TD
    A[Requisicao] --> B{Rota publica?}
    B -->|sim| Z[Executa sem tenant]
    B -->|nao| C{Autenticado?}
    C -->|nao| D[Redireciona para login]
    C -->|sim| E{Superuser?}
    E -->|sim| Z
    E -->|nao| F[Busca primeira membership ativa]
    F --> G{Membership encontrada?}
    G -->|nao| H[403 PermissionDenied]
    G -->|sim| I[Define current_brokerage]
    I --> J[View filtra dados]
```

`CurrentTenantMiddleware` ordena memberships por `created_at` e escolhe a primeira ativa cuja corretora tambem esteja ativa. Ainda nao existe seletor de corretora para usuarios com mais de uma membership.

## Padrao de consulta

```python
Client.objects.for_brokerage(request.current_brokerage)
```

Views baseadas em classe reutilizam `TenantQuerysetMixin`; formularios com `TenantFormMixin` recebem o tenant antes de salvar. Services devem receber a corretora explicitamente, e tasks devem transportar apenas IDs serializaveis e revalidar `brokerage_id` ao consultar.

!!! danger "Regra de isolamento"
    Nunca use `Model.objects.get(pk=...)` para uma entidade tenant-owned em uma rota privada. Inclua o tenant no queryset antes de resolver o objeto, inclusive em download, export, admin, task e tool de IA.

## Invariantes

- Relacoes entre cliente, seguradora, ramo, proposta, apolice, item, sinistro e comissao devem pertencer a mesma corretora.
- `clean()`, forms e services implementam validacoes cruzadas; `save()` nao chama `full_clean()` automaticamente.
- Tools em `ai_agents/tools.py` usam `for_brokerage()`.
- O admin compartilhado restringe querysets e FKs de usuarios comuns.
- Anexos e relatorios sao localizados pelo tenant antes de abrir o arquivo.

## Como validar o isolamento

1. Crie duas corretoras e um usuario em cada uma.
2. Em A, crie cliente, proposta, apolice, sinistro, anexo e relatorio.
3. Autentique como usuario de B e tente acessar cada URL usando os IDs de A.
4. Confirme resposta `404` ou `403`, nunca conteudo ou metadados de A.
5. Repita para POSTs, download, admin, Celery e tools de IA.

## Limitacoes conhecidas

- Roles sao persistidas, mas a matriz detalhada de permissoes do PRD ainda nao esta aplicada a todas as views.
- Superusers seguem sem `current_brokerage`; views normais que presumam um tenant podem nao ser adequadas para eles.
- A seguranca depende do uso consistente dos managers, mixins, forms e services.
