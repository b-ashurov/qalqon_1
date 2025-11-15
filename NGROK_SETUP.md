# 🌐 Ngrok Setup - HTTPS Tunnel

## Nima uchun kerak?

Modern browserlar (ayniqsa mobil qurilmalar) **getUserMedia API** (kamera) uchun **HTTPS** talab qiladi. HTTP faqat `localhost` (127.0.0.1) uchun ishlaydi, boshqa IP manzillar uchun HTTPS kerak.

## 📥 Ngrok o'rnatish

### Linux (Ubuntu/Debian):
```bash
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update && sudo apt install ngrok
```

### Boshqa platformalar:
https://ngrok.com/download saytidan yuklab oling

## 🔑 Authtoken sozlash

1. **Ro'yxatdan o'ting:** https://ngrok.com/signup (bepul)
2. **Authtoken oling:** https://dashboard.ngrok.com/get-started/your-authtoken
3. **Terminalda sozlang:**
   ```bash
   ngrok config add-authtoken YOUR_AUTHTOKEN_HERE
   ```

## 🚀 Ishlatish

### Avtomatik (Tavsiya etiladi):
```bash
./run_with_ngrok.sh
```

Bu script:
- Django serverni ishga tushiradi
- Ngrok tunnel yaratadi
- HTTPS URL'ni ko'rsatadi

### Qo'lda:

**Terminal 1 - Django server:**
```bash
python manage.py runserver 0.0.0.0:8000
```

**Terminal 2 - Ngrok:**
```bash
ngrok http 8000
```

## 📱 Qanday ishlatish

1. Ngrok URL'ni oling (masalan: `https://abc123.ngrok-free.app`)
2. Bu URL'ni barcha qurilmalardan (telefon, tablet, desktop) oching
3. Kamera endi ishlaydi! ✅

## ⚠️ Eslatmalar

- **Bepul versiya:** Har safar yangi URL beradi
- **Paid versiya:** Static URL olish mumkin
- **Ngrok web interface:** http://localhost:4040 (tunnel ma'lumotlari)
- **To'xtatish:** Ctrl+C yoki `pkill -f ngrok`

## 🔒 Xavfsizlik

- Ngrok tunnel faqat o'rnatilgan vaqt davomida ochiq
- Har safar yangi URL generatsiya qilinadi
- Production'da to'liq HTTPS (SSL sertifikat) ishlatish tavsiya etiladi

