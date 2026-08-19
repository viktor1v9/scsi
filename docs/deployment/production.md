# Deploy em producao

Este runbook e o contrato para a futura stack Swarm. Ele nao substitui a validacao dos arquivos que serao implementados nas Sprints 20 e 21.

## Pre-requisitos

- VPS Ubuntu atualizada, Docker Engine com Swarm inicializado e dominio gerenciado pela Cloudflare.
- Registry GHCR acessivel pelo cluster.
- Redes overlay `traefik_public` e `app_internal`.
- Volumes persistentes para PostgreSQL, media e ACME.
- Secrets criados fora do repositorio.
- Imagem versionada e previamente testada.

## Fluxo de deploy

```mermaid
flowchart TD
    A[Validar ambiente e secrets] --> B[Login no GHCR]
    B --> C[Pull da imagem versionada]
    C --> D[Validar docker stack config]
    D --> E[Executar migration com advisory lock]
    E --> F[Deploy/update da stack]
    F --> G[Esperar replicas e healthchecks]
    G --> H[Validar HTTPS, logs e filas]
    H -->|falha| I[Rollback]
    H -->|sucesso| J[Registrar versao]
```

Comandos finais dependerao do `scripts/deploy.sh`. O entrypoint do app deve aguardar o banco; migrations nao podem rodar simultaneamente em todas as replicas.

## TLS e roteamento

Traefik deve terminar TLS e obter certificado wildcard por DNS-01. O token Cloudflare entra como Docker Secret. Banco, broker, cache, workers e media nao recebem portas publicas. `/health/` permanece acessivel ao healthcheck sem autenticacao e sem dependencia do banco.

## Verificacoes pos-deploy

```bash
docker stack services scsi
docker service ls
docker service logs scsi_django_app
docker service logs scsi_celery_worker
curl -fsS https://SEU_DOMINIO/health/
```

Confirme ainda login, static, download protegido, criacao de task, consumo das tres filas, escrita em media e emissao do certificado.

## Rollback

Configure `rollback_config` e mantenha a imagem anterior disponivel. Em falha de healthcheck, migration ou smoke test, reverta servicos afetados. Migrations destrutivas exigem estrategia expand/contract, pois rollback da imagem nao restaura automaticamente o schema.

## Criterios de seguranca

- `DEBUG=False`, hosts e origens CSRF restritos.
- `SECRET_KEY` e credenciais fora da imagem.
- `python manage.py check --deploy` avaliado.
- Backups recentes e restore testado antes de mudancas destrutivas.
- Worker Celery ausente da rede publica.
