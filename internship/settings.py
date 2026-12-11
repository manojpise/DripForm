"""
Django settings for internship project.
"""

import importlib.util
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

IS_VERCEL = bool(os.environ.get('VERCEL') or os.environ.get('VERCEL_ENV'))

SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-=cldztbc4jg&xl0!x673!*v2_=p$$eu)=7*f#d0#zs$44xx-h^',
)

DEBUG = os.environ.get(
    'DJANGO_DEBUG',
    'False' if IS_VERCEL else 'True',
).lower() in ('1', 'true', 'yes')

ALLOWED_HOSTS = ['127.0.0.1', 'localhost', '.vercel.app', "dripform.vercel.app"]
if extra_hosts := os.environ.get('DJANGO_ALLOWED_HOSTS', ''):
    ALLOWED_HOSTS.extend(h.strip() for h in extra_hosts.split(',') if h.strip())

CSRF_TRUSTED_ORIGINS = ['https://*.vercel.app' , "https://dripform.vercel.app"]
if extra_origins := os.environ.get('CSRF_TRUSTED_ORIGINS', ''):
    CSRF_TRUSTED_ORIGINS.extend(o.strip() for o in extra_origins.split(',') if o.strip())

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
X_FRAME_OPTIONS = 'DENY'

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'dripform',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

if importlib.util.find_spec('whitenoise') is not None:
    MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')

ROOT_URLCONF = 'internship.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'internship.wsgi.application'

# ============ DATABASE ============
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    import dj_database_url

    DATABASES = {
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=0,
            ssl_require=True,
        )
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': Path('/tmp/db.sqlite3') if IS_VERCEL else (BASE_DIR / 'db.sqlite3'),
        }
    }
    SESSION_ENGINE = 'django.contrib.sessions.backends.signed_cookies'

MESSAGE_STORAGE = 'django.contrib.messages.storage.cookie.CookieStorage'
# ====================================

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

# ============ STATIC FILES ============
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
WHITENOISE_USE_FINDERS = True
WHITENOISE_MAX_AGE = 60
# ======================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ============ EMAIL ============
EMAIL_BACKEND = os.environ.get(
    'EMAIL_BACKEND',
    'django.core.mail.backends.smtp.EmailBackend',
)
# EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_HOST=smtp.ethereal.email
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_SSL = os.environ.get('EMAIL_USE_SSL', 'False').lower() in ('1', 'true', 'yes')
EMAIL_USE_TLS = (
    False
    if EMAIL_USE_SSL
    else os.environ.get('EMAIL_USE_TLS', 'True').lower() in ('1', 'true', 'yes')
)
EMAIL_TIMEOUT = int(os.environ.get('EMAIL_TIMEOUT', '15'))
EMAIL_HOST_USER = (os.environ.get('EMAIL_HOST_USER') or 'adeline.prohaska@ethereal.email').strip()

_raw_email_password = os.environ.get('EMAIL_HOST_PASSWORD') or 'eCx8SwPzGsb41nxJKs'
EMAIL_HOST_PASSWORD = (
    _raw_email_password.replace(' ', '')
    if EMAIL_HOST == 'smtp.gmail.com'
    else _raw_email_password
)

DEFAULT_FROM_EMAIL = (
    os.environ.get('DEFAULT_FROM_EMAIL', '').strip()
    or EMAIL_HOST_USER
    or 'noreply@dripform.com'
)
# ===============================
