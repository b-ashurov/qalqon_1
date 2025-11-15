from pathlib import Path
import os

# Environment variables uchun (python-decouple)
try:
    from decouple import config
    USE_DECOUPLE = True
except ImportError:
    USE_DECOUPLE = False
    # Agar decouple o'rnatilmagan bo'lsa, os.environ ishlatamiz
    def config(key, default=None, cast=None):
        value = os.environ.get(key, default)
        if cast and value:
            return cast(value)
        return value

BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default='django-insecure-your-secret-key-here-change-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=True, cast=bool)

# Production uchun ALLOWED_HOSTS
if DEBUG:
    # Development uchun - barcha hostlar ruxsat etilgan (faqat local network)
    ALLOWED_HOSTS = ['localhost', '127.0.0.1', '192.168.0.216', '*']
else:
    # Production uchun - faqat ma'lum domainlar
    ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost', cast=lambda v: [s.strip() for s in v.split(',')])

# CSRF Trusted Origins - Ngrok va boshqa domainlar uchun
# Django wildcard pattern qo'llab-quvvatlamaydi, shuning uchun har bir Ngrok URL'ni alohida qo'shish kerak
# Development uchun - barcha ngrok URL'larini ruxsat berish
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'http://192.168.0.216:8000',
    # Ngrok URL'lar (middleware avtomatik qo'shadi, lekin ma'lum bir URL'ni qo'shish kerak bo'lsa):
    # 'https://d19a56d86aec.ngrok-free.app',
]

# Ngrok URL'ni avtomatik qo'shish (environment variable orqali)
# Agar ngrok URL bo'lsa, qo'shish: export NGROK_URL="https://your-ngrok-url.ngrok-free.app"
ngrok_url = os.environ.get('NGROK_URL', '')
if ngrok_url:
    CSRF_TRUSTED_ORIGINS.append(ngrok_url)

# Security settings
if DEBUG:
    # Development uchun - CSRF sozlamalarini yumshatish (faqat development!)
    CSRF_COOKIE_SECURE = False
    CSRF_COOKIE_HTTPONLY = False
    SESSION_COOKIE_SECURE = False
else:
    # Production security settings
    SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=True, cast=bool)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    CSRF_COOKIE_HTTPONLY = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_HSTS_SECONDS = 31536000  # 1 yil
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'dormitory',  # Bizning app
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
]

# WhiteNoise middleware faqat production'da (DEBUG=False)
if not DEBUG:
    try:
        import whitenoise
        MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')
    except ImportError:
        pass  # Agar whitenoise o'rnatilmagan bo'lsa, o'tkazib yuborish

# Ngrok CSRF middleware faqat DEBUG rejimida
if DEBUG:
    MIDDLEWARE.append('Yotoqxona_Boshqaruv_Tizimi.middleware.NgrokCSRFMiddleware')

MIDDLEWARE.extend([
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
])

ROOT_URLCONF = 'Yotoqxona_Boshqaruv_Tizimi.urls'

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

WSGI_APPLICATION = 'Yotoqxona_Boshqaruv_Tizimi.wsgi.application'

# Database configuration
# Production uchun PostgreSQL, Development uchun SQLite
if DEBUG:
    # Development - SQLite
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
else:
    # Production - PostgreSQL
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': config('DB_NAME', default='yotoqxona_db'),
            'USER': config('DB_USER', default='postgres'),
            'PASSWORD': config('DB_PASSWORD', default=''),
            'HOST': config('DB_HOST', default='localhost'),
            'PORT': config('DB_PORT', default='5432'),
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'uz'
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# WhiteNoise configuration (production uchun static files)
if not DEBUG:
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files (Talaba rasmlari)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'