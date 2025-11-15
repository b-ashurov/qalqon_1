#!/bin/bash
# Serverni network'da ishga tushirish uchun script

echo "🌐 Server tarmoqda ishga tushmoqda..."
echo ""

# IP manzilni olish
IP=$(hostname -I | awk '{print $1}')
echo "📍 Kompyuter IP manzili: $IP"
echo ""

# Virtual environment aktivlashtirish (agar mavjud bo'lsa)
if [ -d "venv" ]; then
    echo "🔧 Virtual environment aktivlashtirilmoqda..."
    source venv/bin/activate
elif [ -d ".venv" ]; then
    echo "🔧 Virtual environment aktivlashtirilmoqda..."
    source .venv/bin/activate
fi

echo ""
echo "🚀 Django server ishga tushmoqda..."
echo ""
echo "📱 Telefon/Tablet dan kirish uchun:"
echo "   http://$IP:8000"
echo ""
echo "💻 Kompyuterda kirish uchun:"
echo "   http://localhost:8000"
echo "   http://127.0.0.1:8000"
echo ""
echo "⚠️  Eslatma: Telefon va kompyuter bir xil WiFi tarmog'ida bo'lishi kerak!"
echo ""
echo "⏹️  Serverni to'xtatish uchun: Ctrl+C"
echo ""
echo "=" | head -c 60
echo ""

# Server ishga tushirish (barcha network interfacelar uchun)
python3 manage.py runserver 0.0.0.0:8000

