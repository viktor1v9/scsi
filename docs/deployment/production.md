# Deploy em produção

Execute os comandos no manager Linux de um Swarm de nó único em uma VPS Ubuntu. Os volumes locais do Django, do Celery e dos serviços de dados ficam nesse nó. A stack deve se chamar `scsi_v1` para que o Docker crie a rede interna com o nome `scsi_v1_internal`.

## Redes e DNS

Com o Swarm ativo, crie as duas redes externas uma vez. A rede `scsi_v1_egress` dá ao Django e ao worker acesso à OpenAI para o chat e os resumos.

```bash
docker network create --driver overlay --attachable traefik_public
docker network create --driver overlay --attachable scsi_v1_egress
```

A stack provisiona `scsi_v1_internal` como uma overlay com `internal: true`. Somente o Traefik publica portas no host. Ele usa as portas TCP 80 e 443 e redireciona HTTP para HTTPS. No DNS da Cloudflare, aponte `scsi.digital` e `*.scsi.digital` para a VPS. Se usar o proxy da Cloudflare, use o modo TLS **Full (strict)**. Confira as [faixas oficiais da Cloudflare](https://www.cloudflare.com/ips/) antes do deploy e mantenha os IPs confiáveis do entrypoint HTTPS atualizados em `docker-stack.yml`.

## Docker Secrets

Crie um token Cloudflare com `Zone / Zone / Read` e `Zone / DNS / Edit`, limitado à zona `scsi.digital`. Use valores sem quebra de linha e crie cada secret no manager.

```bash
for nome in CLOUDFLARE_DNS_API_TOKEN DJANGO_SECRET_KEY POSTGRES_PASSWORD RABBITMQ_PASSWORD OPENAI_API_KEY; do
  read -rsp "$nome: " valor || break
  printf '\n'
  printf '%s' "$valor" | docker secret create "$nome" - || break
done
unset valor
```

O PostgreSQL e o RabbitMQ usam essas senhas para inicializar volumes vazios. Alterar a credencial de uma instância existente exige atualizar também a senha no próprio serviço. O Django usa cookies seguros e o envio de e-mail fica desativado na stack padrão até a configuração de SMTP.

## Build, validação e deploy

Crie um `.env` de produção no checkout da VPS. O script lê pares `KEY=VALUE` sem executar o conteúdo do arquivo. Mantenha as credenciais nos Docker Secrets.

```dotenv
DEBUG=False
ALLOWED_HOSTS=scsi.digital,.scsi.digital,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=https://scsi.digital,https://*.scsi.digital
TIME_ZONE=America/Sao_Paulo
OPENAI_MODEL=gpt-5.5-mini
ACME_EMAIL=admin@scsi.digital
```

Autentique-se no GHCR no manager e rode o script na VPS.

```bash
docker login ghcr.io
bash scripts/deploy.sh
```

O deploy verifica o Swarm, as redes e os secrets, atualiza o checkout com `git pull --ff-only`, publica a imagem versionada e aguarda a convergência. O script confere quais serviços da aplicação tiveram as tarefas substituídas pelo Swarm e força o rollout dos que ainda usam as tarefas anteriores.

Para usar uma imagem já publicada que inclua os entrypoints da Sprint 21, rode `bash scripts/deploy.sh --skip-build`. A opção `SCSI_IMAGE_TAG` seleciona uma tag específica. Sem tag explícita, o deploy completo usa o commit obtido após o pull, e `--skip-build` usa a tag em execução quando disponível.

O contêiner web aguarda o PostgreSQL, aplica migrations sob advisory lock e roda `collectstatic --clear --noinput` antes do Gunicorn. O WhiteNoise entrega os estáticos coletados no filesystem da própria réplica, permitindo a sobreposição do `start-first`. Worker e Beat aguardam PostgreSQL, RabbitMQ e Redis antes de iniciar.

## Verificações após o deploy

```bash
docker stack services scsi_v1
docker network inspect --format '{{.Driver}} {{.Internal}}' scsi_v1_internal
docker service logs scsi_v1_traefik
docker service logs scsi_v1_celery_worker
curl -fsS https://scsi.digital/health/
```

Para verificar o certificado do origin mesmo com a Cloudflare intermediando o tráfego público, conecte-se ao IP da VPS usando o SNI do domínio. O certificado deve incluir `scsi.digital` e `*.scsi.digital` nos SANs.

```bash
openssl s_client -connect IP_DA_VPS:443 -servername scsi.digital </dev/null \
  | openssl x509 -noout -ext subjectAltName
```

Confirme login, arquivos estáticos, download protegido, escrita em media e consumo das filas `default`, `ai` e `reports`.

## Rollback

Mantenha as tags anteriores disponíveis no GHCR. Para reimplantar uma versão da aplicação nos três serviços, execute `SCSI_IMAGE_TAG=TAG_ANTERIOR bash scripts/deploy.sh --skip-build`. `docker service rollback scsi_v1_django_app` reverte a última atualização do serviço web, que pode ter sido um redeploy da mesma tag. O rollback de imagem preserva o schema do banco e exige migrations compatíveis com a versão anterior.
