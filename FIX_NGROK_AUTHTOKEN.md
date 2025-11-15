# 🔧 Ngrok Authtoken Muammosini Hal Qilish

## Muammo:
```
ERROR: authentication failed: The authtoken you specified is properly formed, but it is invalid.
```

## Yechim:

### 1. Yangi authtoken oling

1. **Dashboard'ga kiring:**
   - https://dashboard.ngrok.com/get-started/your-authtoken

2. **Yangi authtoken nusxalang** (qutichadan ko'chirib oling)

3. **Config fayl manzili:**
   ```
   /home/bekzodbek/snap/ngrok/315/.config/ngrok/ngrok.yml
   ```

### 2. Authtoken sozlash

**Usul 1: Command orqali (Tavsiya etiladi)**
```bash
ngrok config add-authtoken YOUR_NEW_AUTHTOKEN_HERE
```

**Usul 2: Config faylni to'g'ridan-to'g'ri tahrirlash**
```bash
nano /home/bekzodbek/snap/ngrok/315/.config/ngrok/ngrok.yml
```

Fayl ichida:
```yaml
authtoken: YOUR_NEW_AUTHTOKEN_HERE
version: "2"
```

### 3. Test qilish

```bash
ngrok http 8000
```

Agar ishlayotgan bo'lsa, tunnel yaratiladi va URL ko'rsatiladi!

### 4. Server ishga tushirish

```bash
./run_with_ngrok.sh
```

---

## ⚠️ Eslatma:

Agar authtoken noto'g'ri bo'lsa:
- Dashboard'dan yangi authtoken oling
- Eski token o'chirilgan yoki yangilangan bo'lishi mumkin
- Ro'yxatdan o'tgan email'ni tekshiring

