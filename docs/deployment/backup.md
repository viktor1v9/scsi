# Backup e restore

O script `scripts/backup.sh` ainda sera implementado. Este documento define seu contrato e o procedimento de recuperacao a ser validado na Sprint 21.

## Escopo do backup

- Dump consistente do PostgreSQL com `pg_dump` em formato custom ou equivalente.
- Conteudo integral da media protegida.
- Manifesto com data UTC, versao da aplicacao e checksums.
- Compactacao, logs e destino configuravel.
- Rotacao por politica temporal sem remover o ultimo backup valido.
- Credenciais fornecidas por secret/ambiente, nunca gravadas no comando ou arquivo versionado.

```mermaid
flowchart LR
    PG[(PostgreSQL)] --> D[pg_dump]
    M[(Media protegida)] --> A[Arquivo compactado]
    D --> A
    A --> H[Checksum + manifesto]
    H --> R[Repositorio de backup]
    R --> ROT[Retencao/rotacao]
```

## Execucao planejada

```bash
./scripts/backup.sh
```

O script deve falhar com codigo diferente de zero se dump, compactacao, checksum ou copia falhar. Agende via cron/systemd somente depois de uma execucao manual bem-sucedida. A politica final de retencao depende da capacidade da VPS; documente-a junto ao ambiente.

## Procedimento de restore

1. Declare incidente e interrompa escritas: coloque a aplicacao em manutencao e pause workers.
2. Selecione um ponto de restauracao e valide manifesto, checksum, tamanho e legibilidade do dump.
3. Preserve uma copia do banco e da media atuais para analise.
4. Crie banco vazio com owner e extensoes esperadas.
5. Restaure com `pg_restore` quando o dump for custom, ou `psql` quando for SQL.
6. Extraia a media para um diretorio temporario e valide ownership/permissoes.
7. Troque a media de forma atomica ou sincronize-a para o volume definitivo.
8. Execute `python manage.py migrate --plan` e aplique apenas migrations compativeis com a versao restaurada.
9. Inicie Django, valide `/health/`, login, contagens, anexos e relatorios.
10. Reinicie workers, acompanhe filas/logs e encerre a manutencao.

Exemplo conceitual para dump custom:

```bash
createdb --owner=scsi scsi_restore
pg_restore --exit-on-error --clean --if-exists --no-owner --dbname=scsi_restore database.dump
```

Adapte host, usuario e banco por ambiente sem expor senha no historico do shell.

## Teste de recuperacao

Um backup so e confiavel depois de restaurado em ambiente isolado. Periodicamente, meca RPO/RTO, confira entidades por tenant, abra amostras de anexos e relatorios, execute `manage.py check` e registre o resultado.
