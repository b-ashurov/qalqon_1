#!/bin/bash
# Ngrok muammosini hal qilish scripti

echo "🔧 Ngrok muammosini hal qilish..."
echo ""

# 1. Ngrok o'rnatilganini tekshirish
if ! command -v ngrok &> /dev/null; then
    echo "❌ Ngrok topilmadi!"
    echo ""
    echo "📥 O'rnatish:"
    echo "   sudo snap install ngrok"
    echo "   (Parol: bekki900)"
    echo ""
    exit 1
fi

echo "✅ Ngrok o'rnatilgan: $(ngrok version)"
echo ""

# 2. Config faylni ko'rsatish
echo "📋 Ngrok config manzili:"
ngrok config check
echo ""

# 3. Yangi authtoken sozlash
echo "🔑 Yangi authtoken sozlash:"
echo ""
echo "1. Quyidagi saytga kiring:"
echo "   https://dashboard.ngrok.com/get-started/your-authtoken"
echo ""
echo "2. Yangi authtoken oling va quyidagi buyruqni bajaring:"
echo "   ngrok config add-authtoken YOUR_NEW_AUTHTOKEN"
echo ""
echo "Yoki avval eski config'ni o'chirib, keyin yangi qo'shing:"
echo "   ngrok config edit"
echo ""

# 4. Test qilish
echo "🧪 Test qilish:"
echo "   ngrok http 8000"
echo ""
echo "Agar ishlayotgan bo'lsa, tunnel yaratiladi!"
echo ""

