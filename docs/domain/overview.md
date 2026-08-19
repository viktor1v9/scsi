# Dominios funcionais

| Dominio | Capacidades implementadas |
|---|---|
| Corretoras e contas | Cadastro atomico de corretora, owner, membership e pipeline padrao; login por email |
| Clientes e catalogo | Clientes PF/PJ, seguradoras, ramos e coberturas |
| Propostas | Cadastro, itens cobertos, status e conversao controlada |
| Apolices | Geracao a partir de proposta aprovada, itens, endossos e renovacoes |
| Sinistros | Registro vinculado a apolice e item coberto |
| CRM | Pipelines, etapas, negocios, grid e kanban |
| Comissoes | Agentes, produtores, comissao bruta e repasses |
| Dashboard | Indicadores e graficos agregados por tenant |
| Relatorios | PDF/CSV de gestao, seguros, comissoes e CRM |
| Notificacoes | Persistencia, contagem e polling a cada 30 segundos |
| IA | Resumos de entidades, chat por sessao e tools tenant-safe |

## Regras transversais

- Models sensiveis pertencem a uma `Brokerage`.
- Relacoes cruzadas sao validadas por tenant em forms, models ou services.
- Arquivos e relatorios nunca sao servidos como media publica.
- Operacoes criticas, como converter proposta em apolice, usam transacao.
- Tasks recebem identificadores e consultam novamente o estado persistido.

## Cobertura atual

Nem todo modulo possui CRUD simetrico. Propostas nao possuem exclusao pela interface; apolices sao geradas, nao criadas manualmente; renovacoes e comissoes possuem conjuntos de operacoes especificos. A documentacao e a interface devem usar os verbos reais em vez de afirmar "CRUD completo" genericamente.
