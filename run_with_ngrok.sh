#!/bin/bash
# Ngrok bilan HTTPS tunnel yaratish va serverni ishga tushirish

echo "🌐 Ngrok tunnel orqali HTTPS server ishga tushmoqda..."
echo ""

# Ngrok mavjudligini tekshirish
if ! command -v ngrok &> /dev/null; then
    echo "❌ Ngrok topilmadi!"
    echo ""
    echo "📥 Ngrok o'rnatish:"
    echo "   Linux:"
    echo "   curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null && echo 'deb https://ngrok-agent.s3.amazonaws.com buster main' | sudo tee /etc/apt/sources.list.d/ngrok.list && sudo apt update && sudo apt install ngrok"
    echo ""
    echo "   Yoki: https://ngrok.com/download dan yuklab oling"
    echo ""
    echo "🔑 Ngrok authtoken o'rnatish (https://dashboard.ngrok.com/get-started/your-authtoken):"
    echo "   ngrok config add-authtoken YOUR_AUTHTOKEN"
    echo ""
    exit 1
fi

# Virtual environment aktivlashtirish
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Django serverni background'da ishga tushirish
echo "🚀 Django server ishga tushmoqda..."
python3 manage.py runserver 0.0.0.0:8000 > /tmp/django_server.log 2>&1 &
DJANGO_PID=$!

# Server ishga tushganini kutish
sleep 3

echo "✅ Django server ishga tushdi (PID: $DJANGO_PID)"
echo ""
echo "🔗 Ngrok tunnel ochilmoqda..."
echo ""

# Ngrok tunnel yaratish
ngrok http 8000 --log=stdout &
NGROK_PID=$!

# Ngrok URL'ni olish
sleep 8

# Ngrok API orqali URL'ni olish
if command -v curl &> /dev/null; then
    NGROK_URL=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | grep -o 'https://[^"]*\.ngrok-free\.app' | head -1)
    
    if [ -z "$NGROK_URL" ]; then
        NGROK_URL=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | grep -o 'https://[^"]*\.ngrok\.io' | head -1)
    fi
    
    if [ -z "$NGROK_URL" ]; then
        NGROK_URL=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | grep -o '"public_url":"https://[^"]*"' | grep -o 'https://[^"]*' | head -1)
    fi
else
    echo "⚠️  curl topilmadi. Ngrok web interface dan URL'ni ko'ring."
fi

if [ -z "$NGROK_URL" ]; then
    echo "⚠️  Ngrok URL topilmadi. Quyidagilarni tekshiring:"
    echo ""
    echo "1. Ngrok web interface: http://localhost:4040 - bu yerdan URL'ni ko'rasiz"
    echo "2. Authtoken to'g'riligini tekshiring:"
    echo "   ngrok config check"
    echo "3. Yangi authtoken oling: https://dashboard.ngrok.com/get-started/your-authtoken"
    echo ""
    echo "📱 Telefon/Tablet dan kirish uchun ngrok web interface'dan URL'ni oling!"
else
    echo "✅ Ngrok tunnel yaratildi!"
    echo ""
    echo "🌍 HTTPS URL:"
    echo "   $NGROK_URL"
    echo ""
    echo "📱 Telefon/Tablet/Desktop dan kirish:"
    echo "   $NGROK_URL"
    echo ""
    echo "💻 Local kirish:"
    echo "   http://localhost:8000"
    echo ""
fi

echo ""
echo "📊 Ngrok web interface: http://localhost:4040"
echo ""
echo "⏹️  Serverni to'xtatish uchun: Ctrl+C yoki 'pkill -f ngrok' va 'pkill -f runserver'"
echo ""
echo "=" | head -c 60
echo ""

# Script to'xtatilganda serverni yopish
trap "kill $DJANGO_PID $NGROK_PID 2>/dev/null; exit" INT TERM

# Wait
wait

