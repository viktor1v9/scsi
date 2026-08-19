# Modelagem de dados

Todos os models de negocio possuem `created_at` e `updated_at` direta ou indiretamente. O diagrama destaca agregados e relacoes principais; campos auxiliares foram omitidos para legibilidade.

```mermaid
erDiagram
    BROKERAGE ||--o{ BROKERAGE_MEMBERSHIP : possui
    USER ||--o{ BROKERAGE_MEMBERSHIP : participa
    BROKERAGE ||--o{ CLIENT : isola
    BROKERAGE ||--o{ INSURER : isola
    BROKERAGE ||--o{ INSURANCE_LINE : isola
    INSURANCE_LINE ||--o{ COVERAGE : oferece
    CLIENT ||--o{ PROPOSAL : solicita
    INSURER ||--o{ PROPOSAL : recebe
    INSURANCE_LINE ||--o{ PROPOSAL : classifica
    PROPOSAL ||--o{ PROPOSAL_COVERED_ITEM : contem
    PROPOSAL ||--o| POLICY : converte
    POLICY ||--o{ POLICY_COVERED_ITEM : contem
    POLICY ||--o{ CLAIM : origina
    POLICY ||--o{ ENDORSEMENT : altera
    POLICY ||--o{ RENEWAL : renova
    BROKERAGE ||--o{ PIPELINE : possui
    PIPELINE ||--o{ PIPELINE_STAGE : ordena
    PIPELINE_STAGE ||--o{ DEAL : organiza
    POLICY ||--o{ COMMISSION : gera
    COMMISSION ||--o{ COMMISSION_SPLIT : divide
    BROKERAGE ||--o{ ATTACHMENT : protege
    BROKERAGE ||--o{ REPORT_EXPORT : exporta
    BROKERAGE ||--o{ AI_AGENT_SESSION : conversa
    AI_AGENT_SESSION ||--o{ AI_AGENT_MESSAGE : contem
```

## Agregados

| Agregado | Models | Regras centrais |
|---|---|---|
| Identidade | `Brokerage`, `User`, `BrokerageMembership` | Login por email e membership unica por usuario/corretora |
| Catalogo | `Client`, `Insurer`, `InsuranceLine`, `Coverage` | Cadastros segregados por tenant |
| Comercial | `Proposal`, `ProposalCoveredItem` | Participantes e itens do mesmo tenant |
| Contrato | `Policy`, `PolicyCoveredItem`, `Endorsement`, `Renewal` | Apolice unica por proposta e numero unico por tenant |
| Sinistro | `Claim` | Item reclamado deve pertencer a apolice |
| CRM | `Pipeline`, `PipelineStage`, `Deal` | Pipeline padrao com etapas ordenadas |
| Financeiro | `Agent`, `Producer`, `Commission`, `CommissionSplit` | Repasses nao podem exceder a comissao bruta |
| Suporte | `Attachment`, `ReportExport`, `Notification` | Arquivos privados e eventos ao usuario |
| IA | `AIAgentSession`, `AIAgentMessage` | Sessao vinculada a usuario e tenant |

## Fluxo proposta para apolice

O service de geracao abre transacao, bloqueia a proposta com `select_for_update`, revalida tenant e status aprovado, impede duplicidade, copia itens e marca a proposta como convertida. A apolice nao possui criacao manual pela interface.

## Evolucao do schema

Alteracoes devem ser feitas por migrations Django. Antes de entregar:

```bash
python manage.py makemigrations --check --dry-run
python manage.py migrate --plan
python manage.py check
```
