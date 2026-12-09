# Backup e restore

O script `scripts/backup.sh` executa o backup no manager da VPS. Ele lê o banco e o volume de media dos contêineres ativos da stack.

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

## Execução

```bash
bash scripts/backup.sh --dest /var/backups/scsi --retention-days 7
```

Os valores padrão são `/var/backups/scsi` e sete dias. Use `BACKUP_DIR` e `BACKUP_RETENTION_DAYS` para configurá-los via ambiente. `STACK_NAME` tem padrão `scsi_v1`.

O arquivo `scsi-backup-*.tar.gz` contém `database.dump`, `media.tar`, `manifest.txt` e `SHA256SUMS`. O script publica o pacote completo com permissões restritas e só depois remove os backups vencidos. O dump do PostgreSQL é transacional. Para um ponto de recuperação alinhado entre as tabelas e os anexos, pause as escritas durante a captura.

## Procedimento de restore

1. Declare incidente e interrompa escritas: coloque a aplicacao em manutencao e pause workers.
2. Extraia um pacote em um diretório temporário. Execute `sha256sum --strict --check SHA256SUMS` nesse diretório e confira o manifesto e a legibilidade do dump com `pg_restore --list database.dump`.
3. Preserve uma copia do banco e da media atuais para analise.
4. Crie banco vazio com owner e extensoes esperadas.
5. Restaure com `pg_restore` quando o dump for custom, ou `psql` quando for SQL.
6. Extraia `media.tar` em um diretório temporário e valide as permissões e o proprietário da pasta `media/`.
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
