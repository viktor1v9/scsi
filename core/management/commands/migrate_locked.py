from time import monotonic, sleep

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

MIGRATION_LOCK_ID = 987654321
LOCK_TIMEOUT = 120


class Command(BaseCommand):
    help = 'Aplica migrations usando um advisory lock de sessão do PostgreSQL.'

    def handle(self, *args, **options):
        if connection.vendor != 'postgresql':
            raise CommandError('migrate_locked exige PostgreSQL.')

        deadline = monotonic() + LOCK_TIMEOUT
        try:
            with connection.cursor() as cursor:
                while monotonic() < deadline:
                    cursor.execute('SELECT pg_try_advisory_lock(%s)', [MIGRATION_LOCK_ID])
                    if cursor.fetchone()[0]:
                        break
                    sleep(min(1, max(0, deadline - monotonic())))
                else:
                    raise CommandError('Tempo limite excedido ao aguardar o lock de migrations.')

            call_command('migrate', interactive=False, verbosity=options['verbosity'])
        finally:
            # As migrations usam esta sessão. Fechá-la libera o lock inclusive em caso de erro.
            connection.close()
