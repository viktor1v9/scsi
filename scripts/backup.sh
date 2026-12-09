#!/usr/bin/env bash
set -euo pipefail
umask 077

usage() {
    cat <<'EOF'
Uso: backup.sh [--dest DIRETÓRIO] [--retention-days DIAS]
  BACKUP_DIR             Destino padrão: /var/backups/scsi
  BACKUP_RETENTION_DAYS  Retenção padrão: 7 dias
  STACK_NAME             Nome da stack Swarm (padrão: scsi_v1)
EOF
}

log() {
    printf '[%s] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >&2
}

die() {
    log "Erro: $*"
    exit 1
}

running_container() {
    local service=$1
    local containers
    containers=$(docker ps --no-trunc --filter status=running \
        --filter "label=com.docker.swarm.service.name=$service" --format '{{.ID}}') \
        || die "Não foi possível consultar as tarefas locais de $service."
    [[ -n $containers ]] || die "Nenhuma tarefa local em execução para $service."
    [[ $containers != *$'\n'* ]] \
        || die "Há múltiplas tarefas locais em execução para $service. Aguarde o fim do rollout."
    printf '%s\n' "$containers"
}

cleanup() {
    rm -f -- "$staging/database.dump" "$staging/media.tar" "$staging/manifest.txt" \
        "$staging/SHA256SUMS" "$staging/backup.tar.gz"
    rmdir -- "$staging"
}

backup_dir=${BACKUP_DIR:-/var/backups/scsi}
retention_days=${BACKUP_RETENTION_DAYS:-7}
stack_name=${STACK_NAME:-scsi_v1}

while (( $# )); do
    case $1 in
        --dest)
            [[ -n ${2:-} ]] || die "Informe o diretório após --dest."
            backup_dir=$2
            shift 2
            ;;
        --retention-days)
            [[ -n ${2:-} ]] || die "Informe o número de dias após --retention-days."
            retention_days=$2
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            die "Opção desconhecida: $1. Consulte --help."
            ;;
    esac
done

[[ $retention_days =~ ^[0-9]+$ && $retention_days =~ [1-9] ]] \
    || die "A retenção deve ser um número inteiro positivo de dias."
retention_cutoff=$(date -u --date="$retention_days days ago" +%s) \
    || die "Não foi possível calcular o limite de retenção."

mkdir -p -- "$backup_dir" || die "Não foi possível criar o destino $backup_dir."
backup_dir=$(cd -- "$backup_dir" && pwd -P) || die "Não foi possível abrir o destino."
exec {lock_fd}>>"$backup_dir/.scsi-backup.lock" || die "Não foi possível abrir o bloqueio do destino."
flock -n "$lock_fd" || die "Não foi possível obter o bloqueio. Verifique se há outro backup em execução no destino."

postgres_service="${stack_name}_postgresql"
django_service="${stack_name}_django_app"
postgres_container=$(running_container "$postgres_service")
django_container=$(running_container "$django_service")
django_image=$(docker inspect --type container --format '{{.Config.Image}}' "$django_container") \
    || die "Não foi possível identificar a imagem da tarefa Django."
[[ -n $django_image ]] || die "A tarefa Django não informou sua imagem."

created_at_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)
backup_stamp=$(date -u +%Y%m%dT%H%M%S.%NZ)
archive_name="scsi-backup-$backup_stamp.tar.gz"
staging=$(mktemp -d -- "$backup_dir/.scsi-backup.XXXXXXXX") \
    || die "Não foi possível criar o diretório temporário no destino."
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

log "Gerando dump do PostgreSQL."
# A leitura do secret e a expansão das variáveis ocorrem dentro da tarefa.
docker exec "$postgres_container" sh -ec '
    PGPASSWORD=$(cat "${POSTGRES_PASSWORD_FILE:-/run/secrets/POSTGRES_PASSWORD}")
    test -n "$PGPASSWORD"
    export PGPASSWORD
    exec pg_dump --host=127.0.0.1 --no-password --username="$POSTGRES_USER" \
        --dbname="$POSTGRES_DB" --format=custom
' >"$staging/database.dump" || die "Falha no pg_dump."
[[ $(head -c 5 -- "$staging/database.dump") == PGDMP ]] \
    || die "O dump retornado não tem o cabeçalho do formato custom."

log "Copiando a mídia da tarefa Django."
docker exec "$django_container" tar -C /app -cf - media >"$staging/media.tar" \
    || die "Falha ao copiar /app/media."
tar -tf "$staging/media.tar" >/dev/null || die "O arquivo de mídia não pode ser lido."

log "Gerando o manifesto, os checksums e o pacote."
(
    cd -- "$staging" || exit 1
    printf 'created_at_utc=%s\napplication_image=%s\nchecksums=SHA256SUMS\n' \
        "$created_at_utc" "$django_image" >manifest.txt || exit 1
    sha256sum database.dump media.tar manifest.txt >SHA256SUMS || exit 1
    tar -czf backup.tar.gz database.dump media.tar manifest.txt SHA256SUMS || exit 1
    gzip -t backup.tar.gz
) || die "Falha ao gerar ou verificar o pacote."

[[ $(running_container "$postgres_service") == "$postgres_container" ]] \
    || die "As tarefas do PostgreSQL mudaram durante o backup."
[[ $(running_container "$django_service") == "$django_container" ]] \
    || die "As tarefas do Django mudaram durante o backup."

# O link publica o pacote completo em uma operação e recusa colisões de nome.
archive="$backup_dir/$archive_name"
ln -T -- "$staging/backup.tar.gz" "$archive" || die "Não foi possível publicar $archive."
log "Backup publicado em $archive."

# Preserve explicitamente o pacote recém-publicado, mesmo em caso de ajuste do relógio.
find "$backup_dir" -maxdepth 1 -regextype posix-extended -type f \
    -regex '.*/scsi-backup-[0-9]{8}T[0-9]{6}\.[0-9]{9}Z\.tar\.gz' \
    ! -name "$archive_name" ! -newermt "@$retention_cutoff" -delete -print \
    || die "O backup foi publicado, mas a rotação falhou."
