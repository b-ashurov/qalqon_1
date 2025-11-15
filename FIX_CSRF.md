# 🔧 CSRF 403 Xatolikni Hal Qilish

## Muammo:
```
CSRF tekshiruvi amalga oshmadi. So'rov bekor qilindi.
Origin checking failed - https://xxx.ngrok-free.app does not match any trusted origins.
```

## ✅ Hal qilingan:

1. **Custom middleware qo'shildi** - Ngrok URL'larini avtomatik trusted origins ga qo'shadi
2. **CSRF settings yumshatildi** - Development uchun
3. **Middleware CSRF'dan oldin** ishlaydi

## 🔄 Qanday ishlatish:

### 1. Serverni qayta ishga tushiring:

Avval eski serverni to'xtating (Ctrl+C), keyin:

```bash
./run_with_ngrok.sh
```

Yoki qo'lda:
```bash
# Terminal 1
python manage.py runserver 0.0.0.0:8000

# Terminal 2  
ngrok http 8000
```

### 2. Browser'da sahifani yangilang (F5 yoki Ctrl+R)

Middleware Ngrok URL'ni avtomatik aniqlaydi va trusted origins ga qo'shadi.

### 3. Terminal'da ko'rasiz:

```
✅ Ngrok URL trusted origins ga qo'shildi: https://xxx.ngrok-free.app
```

Bu xabar ko'rsatilsa, middleware ishlayapti!

## ⚠️ Agar hali ham 403 xatolik bo'lsa:

**Usul 1: Ngrok URL'ni settings.py ga qo'shing**

`settings.py` faylida:
```python
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'http://192.168.0.216:8000',
    'https://d19a56d86aec.ngrok-free.app',  # <-- Bu yerga o'z ngrok URL'ni qo'shing
]
```

**Usul 2: Browser cache ni tozalang**

- Ctrl+Shift+Delete
- Cached images and files
- Clear

**Usul 3: Incognito mode'da ochib ko'ring**

## 🎯 Test qilish:

1. Ngrok URL'ni oching
2. Login sahifasiga kiring
3. Login/parol kiriting
4. 403 xatolik bo'lmasligi kerak

