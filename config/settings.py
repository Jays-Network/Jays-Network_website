"""
Django settings for config project.
"""

from pathlib import Path
import os
import sys
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# DJANGO_SECRET_KEY must be set in .env. There is deliberately no fallback in production.
# Local development (DJANGO_DEBUG=1) and `manage.py test` get a throwaway key instead.
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', '')
if not SECRET_KEY:
    if os.getenv('DJANGO_DEBUG', '0') == '1' or (len(sys.argv) > 1 and sys.argv[1] == 'test'):
        SECRET_KEY = 'dev-only-insecure-key-not-for-production-' + 'x' * 20
    else:
        raise ImproperlyConfigured('Set DJANGO_SECRET_KEY in the environment or .env.')

# Off unless DJANGO_DEBUG=1 is set (e.g. on a dev machine). Never on in production.
DEBUG = os.getenv('DJANGO_DEBUG', '0') == '1'

ALLOWED_HOSTS = ['jays-network.com', 'www.jays-network.com', '127.0.0.1', 'localhost']

# --- SECURITY & PROXY SETTINGS ---
# This tells Django to trust the X-Forwarded-Proto header sent by Cloudflare
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
CSRF_TRUSTED_ORIGINS = ['https://jays-network.com', 'https://www.jays-network.com']

# Application definition
INSTALLED_APPS = [
    'core',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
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

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
# Django 5.1+ ignores STATICFILES_STORAGE, so the old setting did nothing. Hashed file
# names from the manifest replace the manual ?v= cache-busting bumps.
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}
# If collectstatic was skipped for a file, serve it unhashed instead of raising a 500.
WHITENOISE_MANIFEST_STRICT = False

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# --- PRODUCTION HARDENING (Cloudflare terminates TLS in front of the tunnel) ---
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
X_FRAME_OPTIONS = 'DENY'

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'loggers': {'core': {'handlers': ['console'], 'level': 'INFO'}},
}

# Certificate images are NOT public static files. Originals and the watermarked web copies live
# outside the repo and outside STATIC_ROOT; core.views.certificate_image serves the web copies.
CERT_PRIVATE_DIR = Path(os.getenv('CERT_PRIVATE_DIR', BASE_DIR.parent / 'private_certs'))

# --- Local threat feed (replaces the old Supabase feed) ---
# Shared secret that SENTINEL_EDGE sends as "Authorization: Bearer <token>". Unset = ingest disabled.
THREAT_INGEST_TOKEN = os.getenv('THREAT_INGEST_TOKEN', '')
THREAT_INGEST_RATE_LIMIT = int(os.getenv('THREAT_INGEST_RATE_LIMIT', '120'))  # requests/minute/address
THREAT_RETENTION_DAYS = int(os.getenv('THREAT_RETENTION_DAYS', '30'))
THREAT_MAX_ROWS = int(os.getenv('THREAT_MAX_ROWS', '50000'))
