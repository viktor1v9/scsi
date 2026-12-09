#!/bin/sh
set -eu

case "${1:-}" in
    web|worker|beat)
        role="$1"
        shift
        if [ "$#" -eq 0 ]; then
            echo "Informe o comando do serviço $role." >&2
            exit 2
        fi

        python -m docker.wait_for_db "$role"
        if [ "$role" = web ]; then
            python manage.py migrate_locked
            python manage.py collectstatic --clear --noinput
        fi
        ;;
esac

exec "$@"
