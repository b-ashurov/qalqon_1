# 🚀 Ngrok Tezkor O'rnatish

## 1️⃣ Ngrok o'rnatish

Terminalda quyidagi buyruqlarni bajaring:

```bash
sudo snap install ngrok
```

**Yoki:**

```bash
# Ubuntu/Debian uchun
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update
sudo apt install ngrok
```

## 2️⃣ Authtoken sozlash

```bash
ngrok config add-authtoken 34vBX3IssAsscyHiwybVltQkeLb_3nZcEqLAYNq5n85upQsr6
```

## 3️⃣ Server ishga tushirish (HTTPS bilan)

```bash
./run_with_ngrok.sh
```

Bu script:
- Django serverni ishga tushiradi
- Ngrok HTTPS tunnel yaratadi
- HTTPS URL'ni ko'rsatadi

## 4️⃣ Telefon/Tablet dan kirish

Ngrok bergan URL'ni (masalan: `https://abc123.ngrok-free.app`) telefon yoki tablet browserida oching. **Kamera ishlaydi!** ✅

---

## Yoki qo'lda:

**Terminal 1 (Django server):**
```bash
python manage.py runserver 0.0.0.0:8000
```

**Terminal 2 (Ngrok):**
```bash
ngrok http 8000
```

Ngrok URL'ni ko'rasiz - uni barcha qurilmalardan ishlatishingiz mumkin!

