# IA com LangChain e LangGraph

## Componentes implementados

- `EntitySummaryAgent`: resume cliente, proposta, apolice ou sinistro.
- `BrokerageChatAgent`: responde perguntas usando contexto restrito a corretora.
- Context builders: transformam dados do dominio em contexto controlado.
- LangGraph: cada agente usa atualmente um grafo de um no.
- Persistencia: sessoes e mensagens de chat ficam vinculadas a usuario e tenant.

```mermaid
flowchart LR
    U[Usuario] --> V[View]
    V -->|brokerage_id + entity_id| Q[Task Celery]
    Q --> DB[(Dados do tenant)]
    DB --> C[Context builder]
    C --> G[LangGraph]
    G --> L[LangChain / OpenAI]
    L --> S[Salva resumo]
    S --> N[Notificacao]
```

## Resumos

As tasks de resumo usam a fila `ai`, reconsultam a entidade pelo tenant e persistem o texto no model correspondente. Sem `OPENAI_API_KEY`, o agente oferece fallback local para manter o fluxo utilizavel em desenvolvimento.

## Chat

O chat recebe a pergunta em uma requisicao HTTP normal, executa o agente e persiste pergunta e resposta. As oito mensagens mais recentes compoem o historico. A animacao de digitacao e visual e ocorre depois que a resposta completa chega ao browser; nao ha SSE ou WebSocket.

## Prompts e contexto

Prompts devem:

- declarar a funcao do agente e o formato esperado;
- usar somente contexto fornecido pelas tools;
- evitar inferir dados ausentes;
- nunca solicitar ou revelar dados de outra corretora;
- produzir texto objetivo em portugues;
- tratar a saida do modelo como conteudo nao confiavel.

## Limitacoes e seguranca

- Nao existe resumo de `Deal`, embora esteja previsto no PRD.
- O Markdown retornado pelo modelo e convertido para HTML sem sanitizador explicito; nao inclua segredos no contexto e saneie a saida antes de ampliar fontes nao confiaveis.
- Logs nao devem registrar prompts completos contendo dados pessoais.
- Custos, timeout, retry e limites por plano ainda precisam de politica operacional.
