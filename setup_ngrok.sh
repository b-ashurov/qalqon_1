#!/bin/bash
# Ngrok o'rnatish va sozlash scripti

echo "📥 Ngrok o'rnatilmoqda..."
echo ""

# Ngrok o'rnatish (snap orqali - eng oson usul)
echo "1. Snap orqali o'rnatilmoqda..."
sudo snap install ngrok

echo ""
echo "✅ Ngrok o'rnatildi!"
echo ""

# Authtoken sozlash
echo "2. Authtoken sozlanmoqda..."
ngrok config add-authtoken 34vBX3IssAsscyHiwybVltQkeLb_3nZcEqLAYNq5n85upQsr6

echo ""
echo "✅ Ngrok sozlandi!"
echo ""
echo "🚀 Endi server ishga tushirish:"
echo "   ./run_with_ngrok.sh"
echo ""

