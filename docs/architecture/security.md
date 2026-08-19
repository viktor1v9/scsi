# Seguranca e media protegida

## Fronteiras de autorizacao

A sessao Django autentica o usuario; o middleware resolve o tenant; views, forms, services, admin, tasks e tools aplicam o filtro da corretora. CSRF permanece habilitado e o proxy reverso informa HTTPS por `X-Forwarded-Proto`.

```mermaid
sequenceDiagram
    actor U as Usuario
    participant V as View de download
    participant DB as Banco
    participant FS as Storage privado
    U->>V: GET /attachments/UUID/download/
    V->>V: Exige autenticacao e tenant
    V->>DB: attachment por UUID + brokerage
    alt autorizado
        DB-->>V: Metadados
        V->>FS: Abre arquivo interno
        FS-->>V: Stream
        V-->>U: FileResponse
    else outro tenant ou inexistente
        DB-->>V: nenhum resultado
        V-->>U: 404/403 sem metadados
    end
```

## Uploads

- Arquivos sao aceitos para cliente, proposta, apolice e sinistro.
- O limite atual e 10 MB.
- Uma allowlist valida extensoes.
- O nome interno usa UUID e o caminho inclui a corretora e a entidade.
- `MEDIA_ROOT` nao deve ser publicado diretamente por Traefik ou servidor web.
- O MIME informado pelo cliente nao equivale a deteccao do conteudo; essa verificacao permanece uma melhoria futura.

## Downloads e relatorios

Downloads usam `FileResponse` depois de resolver objeto e tenant. Exports de relatorio seguem a mesma fronteira: somente arquivos concluidos e pertencentes a corretora atual podem ser baixados.

## Secrets e producao

- Nunca versionar `.env`, tokens, chaves OpenAI, credenciais de banco ou senha de backup.
- Em producao, `SECRET_KEY` e obrigatoria e `DEBUG` deve ser falso.
- Token Cloudflare, senhas e demais segredos devem entrar pelo Docker Secret ou mecanismo equivalente.
- Execute `python manage.py check --deploy` e trate os alertas aplicaveis antes do rollout.

## Riscos conhecidos

- Roles ainda nao restringem uniformemente todas as operacoes.
- O HTML de respostas de IA e produzido por Markdown e marcado como seguro sem sanitizacao explicita.
- A extensao de upload e validada, mas nao existe inspecao robusta do conteudo.
- `save()` nao executa automaticamente as validacoes de `clean()`.
