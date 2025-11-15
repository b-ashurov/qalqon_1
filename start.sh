#!/bin/bash

# Yotoqxona Boshqaruv Tizimini ishga tushirish skripti

echo "🏢 Yotoqxona Boshqaruv Tizimi"
echo "================================"
echo ""

# Virtual environment yaratish
if [ ! -d "venv" ]; then
    echo "📦 Virtual environment yaratilmoqda..."
    python3 -m venv venv
    echo "✅ Virtual environment yaratildi"
else
    echo "✅ Virtual environment mavjud"
fi

# Virtual environmentni faollashtirish
echo ""
echo "🔄 Virtual environment faollashtirilmoqda..."
source venv/bin/activate

# Kerakli kutubxonalarni o'rnatish
echo ""
echo "📚 Kerakli kutubxonalar o'rnatilmoqda..."
pip install -r requirements.txt

# Migrations tekshirish
echo ""
echo "🗄️  Ma'lumotlar bazasi tayyorlanmoqda..."
python manage.py makemigrations
python manage.py migrate

echo ""
echo "================================"
echo "✅ Tizim tayyor!"
echo ""
echo "Keyingi qadamlar:"
echo "1. Admin foydalanuvchi yaratish: python manage.py createsuperuser"
echo "2. Serverni ishga tushirish: python manage.py runserver"
echo ""
echo "Brauzerda ochish: http://127.0.0.1:8000/"
echo "================================"

