# 🚀 Production Deployment Guide

Bu loyihani production server'ga deploy qilish uchun qadamlab ko'rsatma.

## ⚠️ Production uchun Kerakli O'zgarishlar

### 1. Environment Variables (.env fayl yaratish)

Loyiha ildizida `.env` fayl yarating:

```bash
# .env fayl
SECRET_KEY=your-super-secret-key-here-generate-with-django-secret-key-generator
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

**SECRET_KEY generatsiya qilish:**
```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

### 2. Settings.py ni yangilash

`Yotoqxona_Boshqaruv_Tizimi/settings.py` faylida quyidagilarni o'zgartiring:

```python
import os
from pathlib import Path
from decouple import config  # python-decouple o'rnatish kerak

BASE_DIR = Path(__file__).resolve().parent.parent

# Environment variables
SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-me')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost', cast=lambda v: [s.strip() for s in v.split(',')])

# Production security settings
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# Database - PostgreSQL (production uchun)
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
```

### 3. Requirements.txt ga qo'shish

```bash
# .env fayl bilan ishlash uchun
python-decouple>=3.8

# PostgreSQL uchun
psycopg2-binary>=2.9.0

# Production server uchun
gunicorn>=21.2.0
whitenoise>=6.6.0  # Static files uchun
```

### 4. .gitignore fayl yaratish

```bash
# .gitignore
*.pyc
__pycache__/
*.log
.env
db.sqlite3
media/
staticfiles/
venv/
.venv/
*.swp
*.swo
.DS_Store
```

## 📦 Server'ga O'rnatish

### 1. Server'ga ulanish va kerakli paketlarni o'rnatish

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3-pip python3-venv postgresql postgresql-contrib nginx
```

### 2. PostgreSQL Database yaratish

```bash
sudo -u postgres psql
CREATE DATABASE yotoqxona_db;
CREATE USER yotoqxona_user WITH PASSWORD 'your_secure_password';
ALTER ROLE yotoqxona_user SET client_encoding TO 'utf8';
ALTER ROLE yotoqxona_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE yotoqxona_user SET timezone TO 'Asia/Tashkent';
GRANT ALL PRIVILEGES ON DATABASE yotoqxona_db TO yotoqxona_user;
\q
```

### 3. Loyihani server'ga yuklash

```bash
# Git orqali
git clone <your-repository-url>
cd qalqon_1

# Yoki SCP orqali
scp -r qalqon_1 user@server:/var/www/
```

### 4. Virtual Environment va Dependencies

```bash
cd /var/www/qalqon_1
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 5. Environment Variables sozlash

```bash
nano .env
# Quyidagilarni kiriting:
SECRET_KEY=your-generated-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_NAME=yotoqxona_db
DB_USER=yotoqxona_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432
```

### 6. Database Migration

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

### 7. Media papkasini yaratish

```bash
mkdir -p media/students
chmod -R 755 media/
```

## 🔧 Gunicorn sozlash

### 1. Gunicorn service fayl yaratish

```bash
sudo nano /etc/systemd/system/yotoqxona.service
```

**Ichiga quyidagilarni kiriting:**
```ini
[Unit]
Description=Yotoqxona Boshqaruv Tizimi Gunicorn daemon
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/qalqon_1
Environment="PATH=/var/www/qalqon_1/venv/bin"
ExecStart=/var/www/qalqon_1/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/var/www/qalqon_1/yotoqxona.sock \
    --access-logfile /var/log/yotoqxona/access.log \
    --error-logfile /var/log/yotoqxona/error.log \
    Yotoqxona_Boshqaruv_Tizimi.wsgi:application

[Install]
WantedBy=multi-user.target
```

### 2. Service'ni ishga tushirish

```bash
sudo mkdir -p /var/log/yotoqxona
sudo systemctl daemon-reload
sudo systemctl start yotoqxona
sudo systemctl enable yotoqxona
sudo systemctl status yotoqxona
```

## 🌐 Nginx sozlash

### 1. Nginx config fayl yaratish

```bash
sudo nano /etc/nginx/sites-available/yotoqxona
```

**Ichiga quyidagilarni kiriting:**
```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # SSL sertifikat o'rnatilgandan keyin quyidagilarni qo'shing:
    # listen 443 ssl http2;
    # ssl_certificate /path/to/cert.pem;
    # ssl_certificate_key /path/to/key.pem;

    client_max_body_size 10M;

    location /static/ {
        alias /var/www/qalqon_1/staticfiles/;
    }

    location /media/ {
        alias /var/www/qalqon_1/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/qalqon_1/yotoqxona.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 2. Nginx'ni ishga tushirish

```bash
sudo ln -s /etc/nginx/sites-available/yotoqxona /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## 🔒 SSL Sertifikat (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

## ✅ Tekshirish

1. **Server status:**
   ```bash
   sudo systemctl status yotoqxona
   sudo systemctl status nginx
   ```

2. **Loglarni ko'rish:**
   ```bash
   sudo tail -f /var/log/yotoqxona/error.log
   sudo tail -f /var/log/nginx/error.log
   ```

3. **Browser'da tekshirish:**
   - `http://yourdomain.com` yoki `https://yourdomain.com`

## 🔄 Yangilash (Update)

```bash
cd /var/www/qalqon_1
source venv/bin/activate
git pull  # yoki yangi kodlarni yuklash
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart yotoqxona
```

## 📝 Eslatmalar

1. **Media fayllar backup:** Production'da media fayllarni muntazam backup qiling
2. **Database backup:** PostgreSQL backup strategiyasi yarating
3. **Monitoring:** Server monitoring qo'shing (Sentry, New Relic, va h.k.)
4. **Log rotation:** Log fayllarini muntazam tozalash
5. **Security updates:** Server va paketlarni muntazam yangilash

## 🆘 Muammolar va Yechimlar

### Gunicorn ishlamayapti
```bash
sudo systemctl status yotoqxona
sudo journalctl -u yotoqxona -f
```

### Nginx 502 xatosi
- Gunicorn socket fayl ruxsatlarini tekshiring
- Loglarni ko'ring: `sudo tail -f /var/log/nginx/error.log`

### Static fayllar ko'rinmayapti
```bash
python manage.py collectstatic --noinput
sudo chown -R www-data:www-data /var/www/qalqon_1/staticfiles/
```

### Database ulanish xatosi
- PostgreSQL service ishlayotganini tekshiring: `sudo systemctl status postgresql`
- .env fayldagi database ma'lumotlarini tekshiring

