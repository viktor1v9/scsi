import argparse
from http.client import HTTPConnection, HTTPException
from pathlib import Path


def web_is_healthy():
    connection = HTTPConnection('127.0.0.1', 8000, timeout=3)
    try:
        connection.request('GET', '/health/', headers={'Host': 'localhost'})
        return connection.getresponse().status == 200
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def celery_is_running(role):
    # O entrypoint passa o PID 1 ao Celery depois de aguardar as dependências.
    args = Path('/proc/1/cmdline').read_bytes().split(b'\0')
    executables = [arg.rsplit(b'/', 1)[-1] for arg in args[:2]]
    return b'celery' in executables and role.encode() in args[2:]


def main():
    parser = argparse.ArgumentParser(description='Verifica a saúde do processo do contêiner.')
    parser.add_argument('role', choices=('web', 'worker', 'beat'))
    role = parser.parse_args().role
    healthy = web_is_healthy() if role == 'web' else celery_is_running(role)
    raise SystemExit(0 if healthy else 1)


if __name__ == '__main__':
    main()
