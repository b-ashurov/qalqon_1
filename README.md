# 🏢 Yotoqxona Boshqaruv Tizimi (Dormitory Management System)

**Professional, zamonaviy va to'liq funksionalli yotoqxona boshqaruv tizimi**

Django asosida yaratilgan keng funksionalli yotoqxona boshqaruv tizimi. Bu tizim talabalar boshqaruvi, davomat olish, yuz tanib olish, statistika va boshqa ko'plab funksiyalarni bitta platformada birlashtiradi.

---

## 📋 Reja

- [Asosiy xususiyatlar](#-asosiy-xususiyatlar)
- [Texnologiyalar](#-texnologiyalar)
- [O'rnatish va ishga tushirish](#-ornatish-va-ishga-tushirish)
- [Foydalanuvchi turlari](#-foydalanuvchi-turlari)
- [Funksionallik](#-funksionallik)
- [Loyiha struktura](#-loyiha-struktura)
- [Development](#-development)
- [Muammolar va yechimlar](#-muammolar-va-yechimlar)
- [Production Deployment](#-production-deployment)

---

## ✨ Asosiy Xususiyatlar

### 🎯 Asosiy Funksiyalar

- ✅ **To'liq talaba boshqaruvi** - CRUD operatsiyalari (yaratish, o'qish, yangilash, o'chirish)
- ✅ **Yuz tanib olish (Face Recognition)** - DeepFace + ArcFace model bilan avtomatik identifikatsiya
- ✅ **Davomat olish tizimi** - Real-vaqtda davomat olish va boshqarish
- ✅ **Qavat va xona boshqaruvi** - Vizual ko'rinishda qavat va xonalar holati
- ✅ **Statistika paneli** - Keng qamrovli statistika va hisobotlar
- ✅ **Excel export** - To'liq ma'lumotlarni Excel formatida eksport qilish (Barcha talabalar, Haftalik statistika)
- ✅ **Multi-user system** - 5 turdagi foydalanuvchi (Admin, Fakultet, TTJ, Qalqon, Statistika)
- ✅ **Real-time updates** - Real-vaqtda yangilanishlar
- ✅ **Mobile responsive** - Mobil qurilmalarda ham ishlaydi
- ✅ **Secure authentication** - Xavfsiz autentifikatsiya tizimi

### 🚀 Qo'shimcha Xususiyatlar

- 🎨 **Zamonaviy UI/UX** - Bootstrap 5 va custom CSS bilan chiroyli interfeys
- 📱 **Mobile-first design** - Barcha qurilmalarda mukammal ishlaydi
- 🔒 **Session-based security** - Xavfsiz sessiya boshqaruvi
- 📊 **Visual statistics** - Grafiklar va diagrammalar
- 🎯 **Role-based access** - Har bir foydalanuvchi turi uchun alohida panel
- 📝 **Audit trail** - Barcha harakatlar tarixga yoziladi
- 🔍 **Advanced search** - Kuchli qidiruv funksiyasi
- 📸 **Image management** - Rasmlar bilan ishlash

---

## 🛠️ Texnologiyalar

### Backend
- **Django 5.2+** - Asosiy web framework
- **Python 3.8+** - Dasturlash tili
- **SQLite** - Ma'lumotlar bazasi (Production uchun PostgreSQL/MMySQL ko'chirish mumkin)

### Frontend
- **Bootstrap 5** - CSS framework
- **JavaScript (Vanilla)** - Dinamik funksiyalar
- **HTML5/CSS3** - Markup va styling

### Face Recognition
- **DeepFace 0.0.79+** - Yuz tanib olish kutubxonasi
- **TensorFlow 2.13+** - Machine learning framework
- **OpenCV 4.8+** - Computer vision kutubxonasi
- **ArcFace** - Face recognition model

### Qo'shimcha
- **Pillow** - Rasmlar bilan ishlash
- **openpyxl** - Excel fayllar bilan ishlash
- **python-decouple** - Environment variables uchun
- **psycopg2-binary** - PostgreSQL database uchun
- **gunicorn** - Production server
- **whitenoise** - Static files uchun (production)

---

## 🚀 O'rnatish va Ishga Tushirish

### 1. Talablar

- Python 3.8 yoki yuqori versiya
- pip (Python package manager)
- Virtual environment (tavsiya etiladi)
- Internet ulanishi (birinchi marta model yuklanishi uchun)

### 2. Loyihani Klonlash

```bash
git clone <repository-url>
cd qalqon_1
```

### 3. Virtual Environment Yaratish

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 4. Kerakli Kutubxonalarni O'rnatish

```bash
pip install -r requirements.txt
```

**Eslatma:** DeepFace va TensorFlow o'rnatilishi biroz vaqt olishi mumkin (yuklanishi katta). Agar xatolik yuz bersa, quyidagilarni alohida o'rnating:

```bash
pip install deepface>=0.0.79
pip install opencv-python>=4.8.0
pip install tensorflow>=2.13.0
pip install tf-keras>=2.15.0
```

**Production uchun qo'shimcha paketlar:**
```bash
pip install python-decouple>=3.8  # Environment variables
pip install psycopg2-binary>=2.9.0  # PostgreSQL (production)
pip install gunicorn>=21.2.0  # Production server
pip install whitenoise>=6.6.0  # Static files (production)
```

### 5. Ma'lumotlar Bazasini Tayyorlash

```bash
# Migrations yaratish
python manage.py makemigrations

# Ma'lumotlar bazasini yaratish
python manage.py migrate
```

### 6. Superuser (Admin) Yaratish

```bash
python manage.py createsuperuser
```

Keyin username, email va parol kiriting.

### 7. Static Fayllarni To'plash (ixtiyoriy)

```bash
python manage.py collectstatic --noinput
```

### 8. Server Ishga Tushirish

#### Local (Kompyuterda)

```bash
python manage.py runserver
```

Server `http://127.0.0.1:8000/` manzilida ishga tushadi.

#### Network (Telefon/Tablet bilan bir xil WiFi tarmog'ida)

**1-usul: Script orqali (tavsiya etiladi)**

```bash
chmod +x run_network.sh
./run_network.sh
```

**2-usul: Qo'lda**

```bash
python manage.py runserver 0.0.0.0:8000
```

Keyin kompyuter IP manzilini toping:

```bash
# Linux/Mac
hostname -I

# Windows
ipconfig
```

**Telefon/Tablet dan kirish:**
1. Telefon va kompyuter bir xil WiFi tarmog'ida bo'lishi kerak
2. Browser ochib, quyidagi manzilni kiriting:
   ```
   http://[KOMPYUTER_IP]:8000
   ```
   Masalan: `http://192.168.0.216:8000`

**⚠️ Eslatmalar:**
- Firewall sozlamalarini tekshiring (8000 port ochiq bo'lishi kerak)
- Ubuntu/Debian uchun: `sudo ufw allow 8000`
- **KAMERA ISHLATISH UCHUN HTTPS KERAK!** HTTP'da kamera ishlamaydi (faqat localhost'da ishlaydi)

#### HTTPS orqali (Kamera uchun talab qilinadi - Ngrok)

**Ngrok o'rnatish:**

```bash
# Ubuntu/Debian
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update && sudo apt install ngrok
```

**Ngrok authtoken sozlash:**
1. https://ngrok.com/signup saytiga kiring (bepul ro'yxatdan o'ting)
2. Dashboard'dan authtoken oling: https://dashboard.ngrok.com/get-started/your-authtoken
3. Terminalda quyidagini bajaring:
   ```bash
   ngrok config add-authtoken YOUR_AUTHTOKEN
   ```

**HTTPS orqali server ishga tushirish:**

```bash
chmod +x run_with_ngrok.sh
./run_with_ngrok.sh
```

Bu script:
- Django serverni ishga tushiradi
- Ngrok tunnel yaratadi (HTTPS)
- HTTPS URL'ni ko'rsatadi
- Bu URL'ni telefon/tablet/desktop'dan ishlatishingiz mumkin

**Yoki qo'lda:**

```bash
# Terminal 1: Django server
python manage.py runserver 0.0.0.0:8000

# Terminal 2: Ngrok
ngrok http 8000
```

Ngrok URL ko'rsatiladi (masalan: `https://abc123.ngrok-free.app`) - bu URL'ni barcha qurilmalardan ishlatishingiz mumkin!

**⚠️ Eslatma:** 
- Ngrok bepul versiyada har safar yangi URL beradi
- Ngrok paid versiyasida static URL olish mumkin
- Production'da to'liq HTTPS (SSL sertifikat) ishlatish tavsiya etiladi

---

## 🔐 Foydalanuvchi Turlari

Tizimda 5 turdagi foydalanuvchi mavjud:

### 1. **Admin (Django Admin)**
- **Kirish:** Django admin panel orqali (`/admin/`)
- **Vazifalari:**
  - Barcha modellarni boshqarish
  - Talaba qo'shish (TTJ kesimida) - TTJ bo'limlarini yaratish
  - TTJ_davomat - TTJ etajkomlariga login/parol berish
  - Qalqon Guruhlari - Qalqon guruhlarini boshqarish
  - Statistika Foydalanuvchilar - Statistika paneliga kirish uchun foydalanuvchilar
  - Tyutorlar - Tyutorlarni boshqarish
  - Talabalar - Barcha talabalarni ko'rish va tahrirlash

### 2. **Fakultet (Talaba qo'shish - TTJ kesimida)**
- **Kirish:** Admin panelida "Talaba qo'shish (TTJ kesimida)" bo'limida yaratilgan login/password bilan
- **Vazifalari:**
  - Faqat o'z TTJ'sidagi talabalarni ko'rish
  - Talaba qo'shish (TTJ avtomatik belgilanadi)
  - Talaba tahrirlash
  - Talaba o'chirish
  - Fakultet nomini text input orqali kirish (model yaratmaydi)

### 3. **TTJ (TTJ Davomat)**
- **Kirish:** Admin panelida "TTJ_davomat" bo'limida yaratilgan login/password bilan
- **Vazifalari:**
  - TTJ dashboard - Qavat va xonalar holatini ko'rish
  - Davomat olish paneli - Yuz tanib olish orqali davomat olish
  - Talaba qidirish - ID yoki ism/familiya bo'yicha qidirish
  - Davomat tarixi - Kunlik davomat tarixini ko'rish
  - Talaba qo'shish - O'z TTJ'siga talaba qo'shish

### 4. **Qalqon Guruhi**
- **Kirish:** Admin panelida "Qalqon Guruhlari" bo'limida yaratilgan login/password bilan
- **Vazifalari:**
  - Qalqon dashboard - Barcha talabalarni ko'rish
  - Tekshiruv paneli - Yuz tanib olish orqali talabalarni tekshirish
  - Talaba qidirish - ID yoki ism/familiya bo'yicha qidirish
  - Status tekshiruv - Ruxsat etilgan/etilmagan statusni tekshirish
  - Ball ajratish - Statusiga qarab ball ajratish
  - Tarix - 1 kunlik tekshiruvlar tarixi

### 5. **Statistika Foydalanuvchi**
- **Kirish:** Admin panelida "Statistika Foydalanuvchilar" bo'limida yaratilgan login/password bilan
- **Vazifalari:**
  - Statistika paneli - Keng qamrovli statistika
  - Fakultet bo'yicha statistika
  - TTJ bo'yicha statistika
  - TTJ davomat statistikasi
  - Excel export - Ma'lumotlarni Excel formatida yuklab olish

---

## 🎯 Funksionallik

### 1. Admin Paneli

**Asosiy funksiyalar:**
- Barcha modellarni boshqarish
- User management
- System configuration
- Data management

**Modellar:**
- **Talaba qo'shish (TTJ kesimida)** - TTJ bo'limlarini yaratish (masalan: "1-TTJ", "3-TTJ")
- **TTJ_davomat** - TTJ etajkomlariga login/parol berish
- **Qalqon Guruhlari** - Qalqon guruhlarini boshqarish
- **Statistika Foydalanuvchilar** - Statistika paneliga kirish uchun foydalanuvchilar
- **Tyutorlar** - Tyutorlarni boshqarish
- **Talabalar** - Barcha talabalarni ko'rish va tahrirlash

### 2. Fakultet Paneli (Talaba qo'shish - TTJ kesimida)

**Asosiy funksiyalar:**
- Talabalar ro'yxatini ko'rish (faqat o'z TTJ'sidagi)
- Talaba qo'shish
- Talaba tahrirlash
- Talaba o'chirish

**Xususiyatlar:**
- TTJ raqami avtomatik belgilanadi (login qilingan panel nomidan)
- Fakultet nomi text input orqali kiriladi (yangi model yaratilmaydi)
- Xona to'ldirilganligini tekshirish (4 ta joy)
- Duplicate talaba tekshiruvi

### 3. TTJ Dashboard

**Asosiy funksiyalar:**
- Qavat va xonalar holatini ko'rish
- Talabalar ro'yxatini ko'rish
- Qidiruv funksiyasi
- Filterlar (qavat, xona)

**Vizual ko'rinish:**
- Qavatlar bo'yicha tuzilgan ko'rinish
- Xonalar toq/juft bo'yicha ajratilgan
- Talaba kartochkalari (status ranglari bilan)
- Tooltip - talaba ma'lumotlari

**Status ranglari:**
- 🟢 **Kelgan** - Yashil rang
- 🔴 **Kelmagan** - Qizil rang
- 🟡 **Kechikkan** - Sariq rang
- ⚪ **Davomat olinmagan** - Kulrang rang
- ⚫ **Bo'sh joy** - Oq rang

### 4. TTJ Davomat Paneli

**Asosiy funksiyalar:**
- **Yuz tanib olish (Face Recognition)**
  - Kameradan yuzni avtomatik tanib oladi
  - DeepFace + ArcFace model
  - Real-time recognition
  - Talaba ma'lumotlarini ko'rsatadi
  - "Qaytadan urinish" va "Next" tugmalari
  - Next bosilganda avtomatik "Kelgan" sifatida saqlaydi va kamera ochiq qoladi
  
- **Qo'lda qidirish**
  - Talaba ID yoki ism/familiya bo'yicha qidirish
  - Talaba topilsa, ma'lumotlar ko'rsatiladi
  
- **Davomat olish**
  - "Next" tugmasi bosilganda avtomatik "Kelgan" sifatida saqlaydi
  - Kamera ochiq qoladi (uzluksiz ishlash)
  - "Qaytadan urinish" tugmasi kamerani ochiq qoldiradi

**Tafsilotlar:**
- Talaba ma'lumotlari kartasi:
  - Rasm
  - To'liq ism (Familiya, Ism, Otasining ismi)
  - Status (Ruxsat etilgan/etilmagan)
  - Shaxsiy ma'lumotlar (Ism, Familya, Otasining ismi)
  - Akademik ma'lumotlar (Fakultet, Kurs, Guruh)
  - Yotoqxona ma'lumotlari (TTJ, Qavat, Xona)
  - Aloqa ma'lumotlari (Telefon, Izoh)

### 5. Qalqon Tekshiruv Paneli

**Asosiy funksiyalar:**
- **Yuz tanib olish (Face Recognition)**
  - Kameradan yuzni avtomatik tanib oladi
  - DeepFace + ArcFace model
  - Real-time recognition
  - Talaba ma'lumotlarini ko'rsatadi
  
- **Qo'lda qidirish**
  - Talaba ID yoki ism/familiya bo'yicha qidirish
  - Talaba topilsa, ma'lumotlar ko'rsatiladi
  
- **Status tekshiruv**
  - Talaba statusiga qarab:
    - **Ruxsat etilgan** → "Hammasi yaxshi" tugmasi
    - **Ruxsat etilmagan** → "Ball ajratish" tugmasi
  - Barcha harakatlar tarixga yoziladi (1 kunlik)
  
- **Ball ajratish**
  - Statusiga qarab ball ajratish
  - Ball doirasi ko'rinishida (ranglar bilan)
  - Ball qayta tiklash funksiyasi

**Tafsilotlar:**
- Talaba ma'lumotlari kartasi:
  - Rasm
  - To'liq ism
  - Status (Ruxsat etilgan/etilmagan)
  - Ball (rangli doira ko'rinishida)
  - Shaxsiy, akademik, yotoqxona ma'lumotlari

### 6. Statistika Paneli

**Asosiy funksiyalar:**
- **Umumiy statistika**
  - Jami talabalar soni
  - Ruxsat etilgan/etilmagan talabalar
  - Ball statistikasi (0 ball, 1-3 ball, 4+ ball)
  
- **Fakultet bo'yicha statistika**
  - Jami talabalar soni
  - Ruxsat etilgan/etilmagan talabalar
  - Zero ball talabalar
  - Low ball talabalar (1-3)
  
- **TTJ bo'yicha statistika**
  - Har bir TTJ uchun statistika
  - Faqat mavjud TTJ'lar ko'rsatiladi (admin panelida yaratilgan)
  - Jami talabalar soni
  - Ruxsat etilgan/etilmagan talabalar
  - Zero ball talabalar
  - Low ball talabalar
  
- **TTJ davomat statistikasi**
  - Har bir TTJ uchun davomat statistika
  - Oxirgi 7 kun davomati
  - Grafiklar va diagrammalar
  
- **Haftalik statistika (YANGI!)**
  - Oxirgi 4 hafta ma'lumotlari
  - Qalqon tekshiruvlari soni (Jami, Kirishlar, Ball ajratilganlar, Qaytarilganlar)
  - TTJ davomat statistikasi (Jami, Kelganlar, Kelmaganlar, Kechikkanlar)
  - Tekshirilgan talabalar soni
  - Qulay jadval ko'rinishida (rangli badge'lar bilan)
  
- **Excel export (YANGILANGAN!)**
  - **Barcha Talabalar** sheet - Har bir talaba uchun to'liq ma'lumotlar:
    - Familiya, Ism, Otasining ismi
    - Fakultet, Kurs, Guruh
    - TTJ, Qavat, Xona
    - Status, Ball (rang bilan ko'rsatiladi)
    - **Qalqon tekshiruvlari soni** (yangi!)
    - Telefon, Mas'ul Tyutor, Izoh
    - Yaratilgan va Yangilangan vaqtlar
  - **Hafta 1, Hafta 2, Hafta 3, Hafta 4** sheet'lar (yangi!):
    - Har bir hafta uchun alohida sheet
    - Umumiy statistika (Qalqon tekshiruvlari, TTJ davomat)
    - Bu haftada tekshirilgan talabalar ro'yxati
    - Har bir talaba uchun: F.I.O, Fakultet, TTJ, Qavat, Xona, Tekshiruvlar soni, Ball
  - **Umumiy Statistika** sheet - Jami ko'rsatkichlar va grafiklar
  - **Fakultet Statistika** sheet - Fakultetlar bo'yicha
  - **TTJ Davomat (7 kun)** sheet - TTJ'lar bo'yicha davomat
  - **0 Ball Talabalar** sheet - 0 ball talabalar ro'yxati
  - **1-3 Ball Talabalar** sheet - 1-3 ball talabalar ro'yxati
  - Barcha ma'lumotlar yangilanib boriladi
  - Professional formatda (ranglar, border'lar, grafiklar)

---

## 📁 Loyiha Struktura

```
qalqon_1/
├── dormitory/                    # Asosiy Django app
│   ├── __init__.py
│   ├── models.py                 # Ma'lumotlar bazasi modellari
│   ├── views.py                  # View funksiyalar (business logic)
│   ├── urls.py                   # URL routing
│   ├── admin.py                  # Admin panel sozlamalari
│   ├── apps.py
│   ├── migrations/               # Database migrations
│   ├── templates/                # HTML templates
│   │   ├── admin/                # Admin panel templates
│   │   └── dormitory/            # App templates
│   │       ├── login.html
│   │       ├── fakultet_dashboard.html
│   │       ├── ttj_dashboard.html
│   │       ├── ttj_davomat_panel.html
│   │       ├── qalqon_dashboard.html
│   │       ├── qalqon_tekshiruv.html
│   │       ├── statistika_panel.html
│   │       └── ...
│   ├── static/                   # Static fayllar (CSS, JS, images)
│   │   └── dormitory/
│   │       └── css/
│   │           └── admin_custom.css
│   └── templatetags/             # Custom template tags
│       └── custom_filters.py
├── Yotoqxona_Boshqaruv_Tizimi/  # Asosiy loyiha sozlamalari
│   ├── __init__.py
│   ├── settings.py               # Django settings
│   ├── urls.py                   # Root URL configuration
│   ├── wsgi.py                   # WSGI configuration
│   ├── asgi.py                   # ASGI configuration
│   └── middleware.py             # Custom middleware
├── media/                        # Media fayllar (rasmlar)
│   └── students/                 # Talaba rasmlari
├── staticfiles/                  # Collected static files
├── db.sqlite3                    # SQLite database
├── manage.py                     # Django management script
├── requirements.txt              # Python dependencies
├── README.md                     # Bu fayl
├── DEPLOYMENT.md                 # Production deployment guide
├── .gitignore                    # Git ignore fayl
├── run_network.sh                # Network server script
├── run_with_ngrok.sh             # Ngrok server script
└── setup_ngrok.sh                # Ngrok setup script
```

---

## 🛠️ Development

### Serverni Development Rejimda Ishga Tushirish

```bash
python manage.py runserver 0.0.0.0:8000
```

### Database'ni Ko'rish

```bash
python manage.py dbshell
```

### Migrations Yaratish

```bash
python manage.py makemigrations
python manage.py migrate
```

### Superuser Yaratish

```bash
python manage.py createsuperuser
```

### Static Fayllarni To'plash

```bash
python manage.py collectstatic --noinput
```

---

## ⚠️ Muammolar va Yechimlar

### 1. Face Recognition Ishlamasa

**Muammo:** Face recognition ishlamayapti yoki xatolik bermayapti.

**Yechimlar:**
- DeepFace to'g'ri o'rnatilganini tekshiring:
  ```bash
  pip install deepface>=0.0.79
  pip install opencv-python>=4.8.0
  pip install tensorflow>=2.13.0
  ```
- Talabalarning rasmlari yuklanganini tekshiring
- Browser konsolida xatoliklarni ko'ring (F12)
- Internet ulanishini tekshiring (birinchi marta model yuklanishi uchun)
- Kamera ruxsatini tekshiring (browser so'raydi)

### 2. Kamera Ishlamasa

**Muammo:** Kamera ishlamayapti yoki ruxsat so'ralmayapti.

**Yechimlar:**
- **HTTPS kerak!** HTTP'da kamera ishlamaydi (faqat localhost'da ishlaydi)
- Ngrok orqali HTTPS tunnel yarating:
  ```bash
  ngrok http 8000
  ```
- Browser sozlamalarida kamera ruxsatini tekshiring
- Kamera boshqa dastur tomonidan ishlatilayotganini tekshiring

### 3. Performance Muammolari

**Muammo:** Face recognition sekin ishlayapti.

**Yechimlar:**
- Ko'p sonli talabalar bilan ishlashda face recognition biroz sekin bo'lishi mumkin
- Kelajakda caching yoki background task qo'shish mumkin
- Server resurslarini tekshiring (CPU, RAM)
- Database indexing'ni tekshiring

### 4. Database Muammolari

**Muammo:** Database xatoliklari yoki migration muammolari.

**Yechimlar:**
- Migrations to'g'ri yaratilganini tekshiring:
  ```bash
  python manage.py makemigrations
  python manage.py migrate
  ```
- Database faylini tekshiring (db.sqlite3)
- Agar kerak bo'lsa, database'ni qayta yarating:
  ```bash
  rm db.sqlite3
  python manage.py migrate
  python manage.py createsuperuser
  ```

### 5. Static Fayllar Ko'rinmasa

**Muammo:** CSS yoki JS fayllar yuklanmayapti.

**Yechimlar:**
- Static fayllarni to'plash:
  ```bash
  python manage.py collectstatic --noinput
  ```
- `settings.py` da `STATIC_URL` va `STATIC_ROOT` to'g'ri sozlanganini tekshiring
- Browser cache'ni tozalang (Ctrl+Shift+R)

### 6. Port Muammolari

**Muammo:** Port allaqachon ishlatilmoqda.

**Yechimlar:**
- Boshqa portdan foydalaning:
  ```bash
  python manage.py runserver 0.0.0.0:8001
  ```
- Yoki portni band qilgan jarayonni to'xtating:
  ```bash
  # Linux/Mac
  lsof -ti:8000 | xargs kill -9
  
  # Windows
  netstat -ano | findstr :8000
  taskkill /PID <PID> /F
  ```

---

## 📊 Ma'lumotlar Bazasi Modellari

### 1. Fakultet (Talaba qo'shish - TTJ kesimida)
- `nom` - TTJ nomi (masalan: "1-TTJ", "3-TTJ")
- `login` - Login
- `password` - Parol
- `created_at` - Yaratilgan vaqt

### 2. TTJ (TTJ Davomat)
- `ism` - Ism
- `familya` - Familya
- `login` - Login
- `password` - Parol
- `bino_raqami` - Bino raqami (1-10)
- `created_at` - Yaratilgan vaqt

### 3. QalqonGuruhi
- `nom` - Guruh nomi
- `login` - Login
- `password` - Parol
- `created_at` - Yaratilgan vaqt

### 4. StatistikaUser
- `ism` - Ism
- `familya` - Familya
- `login` - Login
- `password` - Parol
- `faol` - Faol/No faol
- `created_at` - Yaratilgan vaqt
- `updated_at` - Yangilangan vaqt

### 5. Tyutor
- `fakultet` - Fakultet (ForeignKey)
- `ism` - Ism
- `familya` - Familya
- `telefon` - Telefon

### 6. Talaba
- `rasm` - Rasm (ImageField)
- `ism` - Ism
- `familya` - Familya
- `otasining_ismi` - Otasining ismi
- `fakultet` - Fakultet (CharField)
- `masul_tyutor` - Mas'ul tyutor (CharField)
- `kurs` - Kurs (1-4)
- `guruh` - Guruh
- `ttj` - TTJ raqami (1-10, null=True)
- `qavat` - Qavat (null=True)
- `xona` - Xona (null=True)
- `status` - Status (ruxsat_etilgan/ruxsat_etilmagan)
- `telefon` - Telefon
- `ball` - Ball (0-10)
- `izoh` - Izoh
- `created_at` - Yaratilgan vaqt
- `updated_at` - Yangilangan vaqt

### 7. TekshiruvTarixi
- `talaba` - Talaba (ForeignKey)
- `qalqon` - Qalqon guruhi (ForeignKey)
- `kelgan_vaqt` - Kelgan vaqt
- `status` - Status (kirildi/qaytarildi/ball_ajratildi)
- `izoh` - Izoh

### 8. TTJDavomatTarixi
- `talaba` - Talaba (ForeignKey)
- `ttj` - TTJ (ForeignKey)
- `sana` - Sana
- `kelgan_vaqt` - Kelgan vaqt
- `status` - Status (kelgan/kelmagan/kechikkan)
- `izoh` - Izoh

---

## 🔒 Xavfsizlik

### Autentifikatsiya
- Session-based authentication
- Password hashing (Django default)
- CSRF protection
- XSS protection

### Authorization
- Role-based access control
- Session management
- User type checking

### Ma'lumotlar Xavfsizligi
- SQL injection protection (Django ORM)
- File upload validation
- Image validation

---

## 🚀 Production Deployment

Loyiha production deploy qilishga to'liq tayyor! Batafsil ko'rsatmalar uchun `DEPLOYMENT.md` faylini ko'ring.

### Asosiy Qadamlar

1. **Environment Variables (.env fayl)**
   ```bash
   SECRET_KEY=your-generated-secret-key
   DEBUG=False
   ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
   DB_NAME=yotoqxona_db
   DB_USER=yotoqxona_user
   DB_PASSWORD=your_secure_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

2. **Database**
   - SQLite'dan PostgreSQL'ga o'tish (avtomatik sozlanadi)
   - Database backup strategiyasi

3. **Static Files**
   - WhiteNoise bilan avtomatik sozlanadi
   - `collectstatic` bajarish

4. **Media Files**
   - `MEDIA_ROOT` sozlash
   - Media file server sozlash (Nginx)

5. **HTTPS**
   - SSL sertifikat o'rnatish (Let's Encrypt)
   - HTTPS'ga qaytarish

6. **Server**
   - Gunicorn (WSGI server)
   - Nginx (reverse proxy)
   - Systemd (service management)

### Production Features

- ✅ **Environment variables** - python-decouple bilan
- ✅ **PostgreSQL support** - Production database
- ✅ **WhiteNoise** - Static files serving
- ✅ **Security settings** - HTTPS, HSTS, XSS protection
- ✅ **Auto configuration** - DEBUG=False bo'lganda avtomatik sozlanadi

**Batafsil ko'rsatmalar:** `DEPLOYMENT.md` faylida

---

## 📝 License

Bu loyiha ochiq manba kod sifatida taqdim etilgan.

---

## 👨‍💻 Muallif

Loyiha yotoqxona boshqaruvi uchun yaratilgan.

---

## 📞 Aloqa

Savollar yoki takliflar uchun issue oching yoki pull request yuboring.

---

## 🙏 Minnatdorchilik

- Django community
- DeepFace developers
- TensorFlow team
- Bootstrap team
- Barcha ochiq manba kutubxonalar

---

**Yotoqxona Boshqaruv Tizimi** - Professional, zamonaviy va to'liq funksionalli yotoqxona boshqaruv tizimi.
