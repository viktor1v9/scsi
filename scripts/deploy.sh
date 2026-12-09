#!/usr/bin/env bash
set +x
set -euo pipefail

readonly STACK_NAME=scsi_v1
readonly IMAGE_REPOSITORY=ghcr.io/pycodebr/scsi_v1
readonly CONVERGENCE_TIMEOUT=600s
readonly -a APP_SERVICES=(django_app celery_worker celery_beat)
readonly -a STACK_SERVICES=("${APP_SERVICES[@]}" traefik postgresql redis rabbitmq)
readonly -a STACK_SECRETS=(
    CLOUDFLARE_DNS_API_TOKEN DJANGO_SECRET_KEY POSTGRES_PASSWORD
    RABBITMQ_PASSWORD OPENAI_API_KEY
)

fail() {
    printf 'Erro: %s\n' "$*" >&2
    exit 1
}

usage() {
    printf 'Uso: %s [--skip-build]\n' "$0"
}

load_env() {
    local line key value
    local line_number=0
    local debug='' allowed_hosts=''
    local explicit_tag=${SCSI_IMAGE_TAG:-} file_tag=''

    [[ -r .env ]] || fail 'Crie um arquivo .env de produção na raiz do repositório.'
    while IFS= read -r line || [[ -n $line ]]; do
        line_number=$((line_number + 1))
        line=${line%$'\r'}
        [[ $line =~ ^[[:space:]]*($|#) ]] && continue
        [[ $line =~ ^([A-Za-z_][A-Za-z0-9_]*)=(.*)$ ]] \
            || fail "Linha $line_number de .env inválida. Use KEY=VALUE."
        key=${BASH_REMATCH[1]}
        value=${BASH_REMATCH[2]}

        case $key in
            DEBUG) debug=$value ;;
            ALLOWED_HOSTS) allowed_hosts=$value ;;
            SCSI_IMAGE_TAG) file_tag=$value ;;
            CSRF_TRUSTED_ORIGINS|ACME_EMAIL|TIME_ZONE|OPENAI_MODEL) export "$key=$value" ;;
        esac
    done < .env

    [[ $debug == False ]] || fail 'Defina DEBUG=False em .env.'
    [[ ,$allowed_hosts, == *,localhost,* ]] \
        || fail 'Inclua localhost como um item de ALLOWED_HOSTS em .env.'
    [[ ,$allowed_hosts, != *,\*,* ]] || fail 'ALLOWED_HOSTS não pode conter o curinga *.'
    [[ $allowed_hosts != *://* ]] || fail 'Use apenas hosts em ALLOWED_HOSTS.'
    export ALLOWED_HOSTS=$allowed_hosts
    SCSI_IMAGE_TAG=${explicit_tag:-$file_tag}
}

check_swarm() {
    local swarm_status network_status secret network
    swarm_status=$(docker info --format '{{.Swarm.LocalNodeState}} {{.Swarm.ControlAvailable}}' 2>/dev/null) \
        || fail 'Docker indisponível. Verifique o daemon e as permissões do usuário.'
    [[ $swarm_status == 'active true' ]] || fail 'Execute o deploy em um manager ativo do Docker Swarm.'

    for network in traefik_public scsi_v1_egress; do
        network_status=$(docker network inspect \
            --format '{{.Driver}} {{.Scope}} {{.Attachable}} {{.Internal}}' "$network" 2>/dev/null) \
            || fail "Crie a rede overlay externa $network antes do deploy."
        case $network in
            traefik_public)
                [[ $network_status == 'overlay swarm true '* ]] \
                    || fail 'A rede traefik_public deve ser overlay do Swarm e attachable.' ;;
            scsi_v1_egress)
                [[ $network_status == 'overlay swarm '*' false' ]] \
                    || fail 'A rede scsi_v1_egress deve ser overlay do Swarm e permitir saída.' ;;
        esac
    done

    for secret in "${STACK_SECRETS[@]}"; do
        docker secret inspect "$secret" >/dev/null 2>&1 \
            || fail "Crie o Docker Secret $secret antes do deploy."
    done
}

choose_image_tag() {
    local deployed_services=$1 deployed_image
    if [[ -z $SCSI_IMAGE_TAG && $skip_build == true ]] &&
        [[ $'\n'$deployed_services$'\n' == *$'\n'"${STACK_NAME}_django_app"$'\n'* ]]; then
        deployed_image=$(docker service inspect --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}' \
            "${STACK_NAME}_django_app") || fail 'Não foi possível consultar a imagem do Django.'
        if [[ $deployed_image == "$IMAGE_REPOSITORY:"* ]]; then
            deployed_image=${deployed_image%%@*}
            SCSI_IMAGE_TAG=${deployed_image#"$IMAGE_REPOSITORY:"}
        fi
    fi
    if [[ -z $SCSI_IMAGE_TAG ]]; then
        SCSI_IMAGE_TAG=$(git rev-parse --short=12 HEAD) || fail 'Não foi possível obter a revisão do Git.'
    fi
    [[ $SCSI_IMAGE_TAG =~ ^[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$ && $SCSI_IMAGE_TAG != latest ]] \
        || fail 'Defina SCSI_IMAGE_TAG com uma tag versionada válida para Docker.'
    export SCSI_IMAGE_TAG
}

verify_stack() {
    local rows name replicas running desired service status full_image image state
    local -A replica_counts=()
    local replica_pattern='^([0-9]+)/([1-9][0-9]*)$'
    rows=$(docker stack services --format '{{.Name}} {{.Replicas}}' "$STACK_NAME") \
        || fail "Não foi possível consultar os serviços de $STACK_NAME."
    while read -r name replicas; do
        if [[ -n $name ]]; then replica_counts[$name]=$replicas; fi
    done <<< "$rows"

    for service in "${STACK_SERVICES[@]}"; do
        name=${STACK_NAME}_$service
        status=$(docker service inspect \
            --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}|{{with .UpdateStatus}}{{.State}}{{end}}' "$name") \
            || fail "Não foi possível consultar o serviço $name."
        full_image=${status%%|*}
        image=${full_image%%@*}
        state=${status#*|}
        case $state in
            ''|completed) ;;
            *) fail "O serviço $name está com atualização no estado $state. Consulte docker service ps $name." ;;
        esac

        case $service in
            django_app|celery_worker|celery_beat)
                [[ $image == "$IMAGE_REPOSITORY:$SCSI_IMAGE_TAG" ]] \
                    || fail "O serviço $name não está com a tag solicitada." ;;
        esac
        replicas=${replica_counts[$name]-}
        [[ $replicas =~ $replica_pattern ]] || fail "Réplicas inválidas ou ausentes no serviço $name."
        running=${BASH_REMATCH[1]}
        desired=${BASH_REMATCH[2]}
        [[ $running == "$desired" ]] \
            || fail "O serviço $name não convergiu ($replicas). Consulte docker service ps $name."
    done
}

skip_build=false
[[ $# -le 1 ]] || { usage >&2; exit 1; }
case ${1:-} in
    '') ;;
    --skip-build) skip_build=true ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 1 ;;
esac

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
exec {deploy_lock_fd}< . || fail 'Não foi possível abrir o checkout para bloquear o deploy.'
flock -n "$deploy_lock_fd" || fail 'Não foi possível bloquear o deploy. Confira se já há outro deploy neste checkout.'
load_env
check_swarm

git pull --ff-only || fail 'Falha ao atualizar o repositório com git pull --ff-only.'
deployed_services=$(docker service ls --filter "label=com.docker.stack.namespace=$STACK_NAME" --format '{{.Name}}') \
    || fail 'Não foi possível listar os serviços já implantados.'
choose_image_tag "$deployed_services"
image_ref=$IMAGE_REPOSITORY:$SCSI_IMAGE_TAG

docker stack config -c docker-stack.yml >/dev/null 2>&1 \
    || fail 'Falha ao validar docker-stack.yml e as variáveis de configuração.'
if [[ $skip_build == true ]]; then
    docker manifest inspect "$image_ref" >/dev/null 2>&1 \
        || fail 'Não foi possível localizar a tag no GHCR. Confira a tag e o login no registro.'
else
    docker build -t "$image_ref" . || fail 'Falha ao construir a imagem.'
    docker push "$image_ref" || fail 'Falha ao publicar a imagem no GHCR.'
fi

running_task_ids() {
    docker service ps --filter desired-state=running --no-trunc --format '{{.ID}}' "$1" | LC_ALL=C sort
}

declare -A previous_tasks=()
for service in "${APP_SERVICES[@]}"; do
    name=${STACK_NAME}_$service
    if [[ $'\n'$deployed_services$'\n' == *$'\n'"$name"$'\n'* ]]; then
        task_ids=$(running_task_ids "$name") || fail "Não foi possível consultar as tarefas de $name."
        previous_tasks[$name]=$task_ids
    fi
done

timeout "$CONVERGENCE_TIMEOUT" docker stack deploy --detach=false --with-registry-auth -c docker-stack.yml "$STACK_NAME" \
    || fail "Falha ou tempo de convergência excedido. Consulte docker stack ps $STACK_NAME."
verify_stack

# Mudanças em labels ou credenciais podem manter as tarefas anteriores.
# Forçar o rollout após a troca de tarefas sobrescreveria o rollback do Swarm.
for service in "${APP_SERVICES[@]}"; do
    name=${STACK_NAME}_$service
    if [[ -z ${previous_tasks[$name]-} ]]; then continue; fi
    task_ids=$(running_task_ids "$name") || fail "Não foi possível consultar as tarefas de $name."
    if [[ $task_ids == "${previous_tasks[$name]}" ]]; then
        timeout "$CONVERGENCE_TIMEOUT" docker service update --detach=false --force "$name" \
            || fail "Falha ou tempo de convergência excedido. Consulte docker service ps $name."
    fi
done

verify_stack
docker stack services "$STACK_NAME"
printf 'Stack %s convergiu com a imagem %s.\n' "$STACK_NAME" "$image_ref"
