from pathlib import Path
from urllib.parse import quote

import environ
from django.core.exceptions import ImproperlyConfigured

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    TIME_ZONE=(str, 'America/Sao_Paulo'),
)

env_file = BASE_DIR / '.env'
if env_file.exists():
    environ.Env.read_env(env_file)


def read_secret(name, default=''):
    secret_file = env(f'{name}_FILE', default='')
    if secret_file:
        return Path(secret_file).read_text(encoding='utf-8').rstrip('\n')
    return env(name, default=default)


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

DJANGO_ENV = env('DJANGO_ENV', default='development')

SECRET_KEY = read_secret('SECRET_KEY').strip()
if not SECRET_KEY and DJANGO_ENV == 'production':
    raise ImproperlyConfigured('SECRET_KEY must be configured in production.')
if not SECRET_KEY:
    SECRET_KEY = 'django-insecure-local-development-only-change-me'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env.bool('DEBUG', default=DJANGO_ENV != 'production')

ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '127.0.0.1'])
CSRF_TRUSTED_ORIGINS = env.list('CSRF_TRUSTED_ORIGINS', default=[])


# Application definition

INSTALLED_APPS = [
    'core.apps.CoreConfig',
    'base.apps.BaseConfig',
    'brokerages.apps.BrokeragesConfig',
    'accounts.apps.AccountsConfig',
    'clients.apps.ClientsConfig',
    'insurers.apps.InsurersConfig',
    'insurance_lines.apps.InsuranceLinesConfig',
    'proposals.apps.ProposalsConfig',
    'policies.apps.PoliciesConfig',
    'claims.apps.ClaimsConfig',
    'attachments.apps.AttachmentsConfig',
    'crm.apps.CrmConfig',
    'commissions.apps.CommissionsConfig',
    'dashboard.apps.DashboardConfig',
    'reports.apps.ReportsConfig',
    'notifications.apps.NotificationsConfig',
    'ai_agents.apps.AiAgentsConfig',
    'dj_celery_panel',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'accounts.middleware.CurrentTenantMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

if DJANGO_ENV == 'production':
    MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

database_url = env('DATABASE_URL', default='').strip()
if database_url:
    database = env.db('DATABASE_URL')
    if database['ENGINE'] == 'django.db.backends.postgresql':
        postgres_password = read_secret('POSTGRES_PASSWORD', default=None)
        if postgres_password is not None:
            database['PASSWORD'] = postgres_password
    DATABASES = {'default': database}
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        },
    }


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'pt-br'

TIME_ZONE = env('TIME_ZONE')

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'
STATIC_ROOT = env('STATIC_ROOT', default=str(BASE_DIR / 'staticfiles'))
STATICFILES_DIRS = [BASE_DIR / 'design_system']
WHITENOISE_USE_FINDERS = env.bool('WHITENOISE_USE_FINDERS', default=False)

MEDIA_URL = 'media/'
MEDIA_ROOT = env('MEDIA_ROOT', default=str(BASE_DIR / 'media'))

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_REDIRECT_EXEMPT = [r'^health/$']
SESSION_COOKIE_SECURE = DJANGO_ENV == 'production'
CSRF_COOKIE_SECURE = DJANGO_ENV == 'production'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'accounts.User'
LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

EMAIL_BACKEND = env(
    'EMAIL_BACKEND',
    default='django.core.mail.backends.console.EmailBackend',
)
EMAIL_HOST = env('EMAIL_HOST', default='localhost')
EMAIL_PORT = env.int('EMAIL_PORT', default=1025)
EMAIL_HOST_USER = env('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = read_secret('EMAIL_HOST_PASSWORD')
EMAIL_USE_TLS = env.bool('EMAIL_USE_TLS', default=False)
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='no-reply@scsi.digital')

OPENAI_API_KEY = read_secret('OPENAI_API_KEY').strip()
OPENAI_MODEL = env('OPENAI_MODEL', default='gpt-5.5-mini')

REDIS_URL = env('REDIS_URL', default='redis://localhost:6379/0')
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
    }
}

CELERY_BROKER_URL = env('CELERY_BROKER_URL', default=None)
if CELERY_BROKER_URL is None:
    rabbitmq_host = env('RABBITMQ_HOST', default='')
    if rabbitmq_host:
        rabbitmq_user = quote(env('RABBITMQ_USER'), safe='')
        rabbitmq_password = read_secret('RABBITMQ_PASSWORD')
        if not rabbitmq_password:
            raise ImproperlyConfigured('RABBITMQ_PASSWORD must be configured with RABBITMQ_HOST.')
        CELERY_BROKER_URL = f'amqp://{rabbitmq_user}:{quote(rabbitmq_password, safe="")}@{rabbitmq_host}:5672//'
    else:
        CELERY_BROKER_URL = 'amqp://guest:guest@localhost:5672//'
CELERY_RESULT_BACKEND = env('CELERY_RESULT_BACKEND', default='redis://localhost:6379/1')
CELERY_TASK_ALWAYS_EAGER = env.bool('CELERY_TASK_ALWAYS_EAGER', default=DEBUG)
CELERY_TASK_EAGER_PROPAGATES = env.bool('CELERY_TASK_EAGER_PROPAGATES', default=DEBUG)
CELERY_TASK_DEFAULT_QUEUE = 'default'
CELERY_TASK_ROUTES = {
    'reports.tasks.*': {'queue': 'reports', 'routing_key': 'reports'},
    'notifications.tasks.*': {'queue': 'default', 'routing_key': 'default'},
    'ai_agents.tasks.*': {'queue': 'ai', 'routing_key': 'ai'},
}
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
CELERY_ENABLE_UTC = True

DJ_CELERY_PANEL_SETTINGS = {
    'LOAD_DEFAULT_CSS': True,
}

PUBLIC_PATHS = [
    '/',
    '/health/',
    LOGIN_URL,
    '/accounts/logout/',
    '/accounts/register/',
    '/accounts/password-reset/',
    '/accounts/password-reset/done/',
]
PUBLIC_PATH_PREFIXES = [
    STATIC_URL if STATIC_URL.startswith('/') else f'/{STATIC_URL}',
    '/accounts/reset/',
]
