# Tools e guardrails de IA

As tools consultam clientes, propostas, apolices, sinistros, comissoes, renovacoes e metricas do pipeline. Todas recebem o tenant no contexto de execucao e aplicam `for_brokerage()` antes de agregar ou listar dados.

## Contrato de uma tool segura

1. Receber `brokerage` ou `brokerage_id` do contexto autenticado, nunca do texto livre do usuario.
2. Resolver todos os objetos por tenant e identificador.
3. Selecionar somente campos necessarios.
4. Limitar quantidade e tamanho da resposta.
5. Nao retornar caminhos internos, secrets ou dados de autenticacao.
6. Falhar sem revelar se um ID de outro tenant existe.

```python
queryset = Policy.objects.for_brokerage(brokerage)
policy = queryset.get(pk=policy_id)
```

## Guardrails

- Trate prompt e resposta como dados nao confiaveis.
- Nao permita que o modelo escolha ou altere `brokerage_id`.
- Nao ofereca tool generica de SQL ou acesso ao filesystem.
- Registre operacao, duracao e resultado sem copiar dados pessoais integrais.
- Revalide autorizacao antes de executar efeitos colaterais.
- Prefira tools somente de leitura; novas tools mutaveis exigem confirmacao explicita e auditoria.

## Validacao

Teste cada tool com dois tenants e IDs cruzados. A tool deve retornar conjunto vazio ou erro neutro, nunca dados, contagens ou metadados do outro tenant.
