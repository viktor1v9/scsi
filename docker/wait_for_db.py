import argparse
import os
from time import monotonic, sleep

from django.conf import settings
from django.db import OperationalError as DatabaseUnavailable
from django.db import connections
from kombu import Connection
from kombu.exceptions import OperationalError as BrokerUnavailable
from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import ConnectionError as RedisUnavailable
from redis.exceptions import TimeoutError as RedisTimeout
from redis.retry import Retry

CONNECTION_TIMEOUT = 3
STARTUP_TIMEOUT = 120
RETRY_INTERVAL = 2


def check_postgresql():
    database = connections['default']
    if database.vendor != 'postgresql':
        raise SystemExit('O entrypoint exige uma conexão PostgreSQL em DATABASE_URL.')
    database.settings_dict['OPTIONS'].setdefault('connect_timeout', CONNECTION_TIMEOUT)
    try:
        database.ensure_connection()
    finally:
        database.close()


def check_rabbitmq():
    with Connection(settings.CELERY_BROKER_URL, connect_timeout=CONNECTION_TIMEOUT) as broker:
        broker.ensure_connection(max_retries=0, timeout=CONNECTION_TIMEOUT)


def check_redis():
    with Redis.from_url(
        settings.CELERY_RESULT_BACKEND,
        socket_connect_timeout=CONNECTION_TIMEOUT,
        socket_timeout=CONNECTION_TIMEOUT,
        retry=Retry(NoBackoff(), 0),
    ) as redis:
        redis.ping()


def wait_for(service, check, transient_errors, deadline):
    print(f'Aguardando {service}...', flush=True)
    while monotonic() < deadline:
        try:
            check()
        except transient_errors:
            remaining = max(0, deadline - monotonic())
            sleep(min(RETRY_INTERVAL, remaining))
        else:
            print(f'{service} disponível.', flush=True)
            return
    raise SystemExit(f'Tempo limite de inicialização excedido ao aguardar {service}.')


def main():
    parser = argparse.ArgumentParser(description='Aguarda as dependências do serviço.')
    parser.add_argument('role', choices=('web', 'worker', 'beat'))
    parser.add_argument('--timeout', type=int, default=STARTUP_TIMEOUT, metavar='SEGUNDOS')
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error('--timeout deve ser maior que zero.')

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    deadline = monotonic() + args.timeout
    wait_for('PostgreSQL', check_postgresql, (DatabaseUnavailable,), deadline)
    if args.role in ('worker', 'beat'):
        wait_for('RabbitMQ', check_rabbitmq, (BrokerUnavailable, OSError), deadline)
        wait_for('Redis', check_redis, (RedisUnavailable, RedisTimeout), deadline)


if __name__ == '__main__':
    main()
