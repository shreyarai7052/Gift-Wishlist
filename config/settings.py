"""
Django settings for wishlist project.
"""
from pathlib import Path
import environ
import os

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    SECRET_KEY=(str, 'django-insecure-default-change-me'),
    ALLOWED_HOSTS=(list, ['127.0.0.1', 'localhost']),
    DATABASE_URL=(str, f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
    EMAIL_BACKEND=(str, 'django.core.mail.backends.console.EmailBackend'),
    DEFAULT_FROM_EMAIL=(str, 'wishkro Registry <noreply@wishkro.in>'),
    SITE_NAME=(str, 'wishkro'),
    SITE_DOMAIN=(str, 'http://localhost:8000'),
    ADSENSE_CLIENT_ID=(str, 'ca-pub-6492398438484292'),
)

# Read .env file if it exists
if (BASE_DIR / '.env').exists():
    environ.Env.read_env(BASE_DIR / '.env')

SECRET_KEY = env('SECRET_KEY', default='django-insecure-prod-key-1234567890-change-this')
DEBUG = env('DEBUG', default=False)
ALLOWED_HOSTS = ['*']

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Custom apps
    'apps.core',
    'apps.accounts',
    'apps.wishlists',
    'apps.gifts',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'apps.accounts.middleware.VercelSessionSyncMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Allow Firebase signInWithPopup / Google OAuth popups to communicate back to window.opener
SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin-allow-popups'
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
CSRF_TRUSTED_ORIGINS = [
    'https://*.vercel.app',
    'https://wishlistss.vercel.app',
    'https://wishkro.in',
    'https://www.wishkro.in',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.site_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Database
# In Vercel / serverless environments, root filesystem is read-only except /tmp
import shutil

DB_FILE = BASE_DIR / 'db.sqlite3'
IS_READONLY_FS = (
    ('VERCEL' in os.environ)
    or ('VERCEL_ENV' in os.environ)
    or ('AWS_LAMBDA_FUNCTION_NAME' in os.environ)
    or (not os.access(BASE_DIR, os.W_OK))
)

RAW_REMOTE_DB_URL = (
    os.environ.get('DATABASE_URL')
    or os.environ.get('POSTGRES_URL')
    or os.environ.get('STORAGE_URL')
    or ''
)
if RAW_REMOTE_DB_URL:
    DATABASES = {
        'default': env.db_url_config(RAW_REMOTE_DB_URL)
    }
else:
    DATABASES = {
        'default': env.db('DATABASE_URL', default=f"sqlite:///{DB_FILE}")
    }

if 'sqlite' in DATABASES['default'].get('ENGINE', ''):
    DATABASES['default'].setdefault('OPTIONS', {})['timeout'] = 20
    if IS_READONLY_FS:
        TMP_DB = Path('/tmp/db.sqlite3')
        if not TMP_DB.exists() and DB_FILE.exists():
            try:
                shutil.copyfile(DB_FILE, TMP_DB)
            except Exception:
                pass
        if TMP_DB.exists():
            try:
                os.chmod(TMP_DB, 0o666)
            except Exception:
                pass
        DATABASES['default']['NAME'] = str(TMP_DB)
        SESSION_ENGINE = 'django.contrib.sessions.backends.signed_cookies'

# Custom User Model
AUTH_USER_MODEL = 'accounts.User'

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static & Media files (Django 5 STORAGES + Cloudinary media when configured)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

CLOUDINARY_URL = env(
    'CLOUDINARY_URL',
    default='cloudinary://977132237213517:TtRMeBQUQ_y_EurNYWSyEyMWr7g@gt2outvx'
)
if CLOUDINARY_URL:
    from urllib.parse import urlparse
    _parsed_cloudinary = urlparse(CLOUDINARY_URL)
    CLOUDINARY_STORAGE = {
        'CLOUD_NAME': _parsed_cloudinary.hostname or '',
        'API_KEY': _parsed_cloudinary.username or '',
        'API_SECRET': _parsed_cloudinary.password or '',
        'PREFIX': '',
    }
else:
    CLOUDINARY_STORAGE = {
        'CLOUD_NAME': env('CLOUDINARY_CLOUD_NAME', default=''),
        'API_KEY': env('CLOUDINARY_API_KEY', default=''),
        'API_SECRET': env('CLOUDINARY_API_SECRET', default=''),
        'PREFIX': '',
    }

USE_CLOUDINARY = all([
    CLOUDINARY_STORAGE.get('CLOUD_NAME'),
    CLOUDINARY_STORAGE.get('API_KEY'),
    CLOUDINARY_STORAGE.get('API_SECRET'),
])

if USE_CLOUDINARY:
    INSTALLED_APPS += ['cloudinary_storage', 'cloudinary']

STORAGES = {
    'default': {
        'BACKEND': (
            'cloudinary_storage.storage.MediaCloudinaryStorage'
            if USE_CLOUDINARY
            else 'django.core.files.storage.FileSystemStorage'
        ),
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',
    },
}

# File upload limits
MAX_UPLOAD_SIZE = 5 * 1024 * 1024  # 5MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Auth URLs
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'wishlists:dashboard'
LOGOUT_REDIRECT_URL = 'core:landing'

# Email Config
EMAIL_BACKEND = env('EMAIL_BACKEND')
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL')

_raw_site_name = env('SITE_NAME')
SITE_NAME = 'wishkro' if not _raw_site_name or _raw_site_name.lower() in {'giftwish', 'wishkro'} else _raw_site_name
SITE_DOMAIN = env('SITE_DOMAIN')
ADSENSE_CLIENT_ID = env('ADSENSE_CLIENT_ID') or 'ca-pub-6492398438484292'
