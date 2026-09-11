# Troubleshooting

## Aplicacao nao inicia

1. Execute `python manage.py check`.
2. Confirme Python e dependencias de `requirements.txt`.
3. Verifique `.env`, especialmente `SECRET_KEY` em producao e `DATABASE_URL`.
4. Execute `python manage.py showmigrations` e `migrate --plan`.
5. Consulte traceback sem publicar secrets.

## Erro de banco

- Confirme host, porta, database, usuario e rede interna.
- Teste resolucao DNS a partir do container/processo do app.
- Verifique se PostgreSQL esta pronto, nao apenas iniciado.
- Na futura stack Swarm, nao execute migrations concorrentes em replicas; use o advisory lock previsto para o deploy.

## Cache Redis inesperado

O settings usa `REDIS_URL`. No Compose, confirme que o hostname e `redis`, nao `localhost`; na execucao nativa, ajuste a URL para o endereco acessivel pela maquina host.

## Tasks nao executam

- Em desenvolvimento, confirme se eager mode esta ativo; nesse caso a task roda dentro da requisicao.
- Em modo assincrono, valide RabbitMQ, Redis, worker e nomes das filas.
- Execute `celery -A core inspect ping`, `registered` e `active_queues`.
- No Compose, execute esses diagnosticos com `docker compose exec celery_worker celery -A core inspect ping`.
- Confirme que workers escutam `default,ai,reports`.
- Procure estado de falha em `ReportExport` e notificacoes relacionadas.

## IA nao responde

- Sem `OPENAI_API_KEY`, espere o fallback local, nao uma chamada externa.
- Valide modelo, conectividade, quota e timeout sem registrar a chave.
- Confirme que a task recebeu `brokerage_id` correto.
- Para o chat, lembre que a requisicao e sincrona; a digitacao visual nao indica streaming de rede.

## Download retorna 403/404

- Confirme autenticacao e membership ativa.
- Verifique se objeto e arquivo pertencem ao tenant atual.
- Confirme existencia e permissao do arquivo em `MEDIA_ROOT`.
- Nao exponha `MEDIA_ROOT` para contornar a view protegida.

## Static ou interface quebrada

- Execute `collectstatic --noinput` no app correto.
- Verifique a ordem e disponibilidade dos assets do `design_system`.
- O frontend nao usa npm; assets sao servidos por `STATICFILES_DIRS`.
- Divergencias de Bootstrap no design system podem afetar dropdowns e tooltips.

## Certificado ou rota Traefik planejados

Este diagnostico se aplica depois da implementacao da stack das Sprints 20 e 21.

- Valide DNS, propagacao, token Cloudflare e permissao DNS-01.
- Confira routers, services, middlewares e logs do Traefik.
- Confirme que apenas Traefik publica 80/443 e que Django esta nas duas redes necessarias.

## Build da documentacao falha

```bash
python -m pip install -r requirements.txt
mkdocs build --strict
```

Erros comuns sao pagina ausente no `nav`, link relativo incorreto, YAML mal indentado ou bloco Mermaid sem fechamento.

## Escalonamento

Registre horario, ambiente, versao da imagem/commit, impacto, passos para reproduzir e logs sanitizados. Preserve evidencias antes de rollback ou restore e nunca inclua senhas, tokens, documentos pessoais ou prompts completos.
