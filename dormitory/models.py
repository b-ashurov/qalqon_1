from django.db import models
from django.utils import timezone
from datetime import timedelta
import random
import string


def generate_password(length=8):
    """8 ta tasodifiy parol generatsiya qilish"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


# ==================== TALABA QO'SHISH (TTJ KESIMIDA) ====================
class Fakultet(models.Model):
    nom = models.CharField(max_length=200, unique=True, verbose_name='TTJlar ro\'yxati')
    login = models.CharField(max_length=100, unique=True, verbose_name='Login')
    password = models.CharField(max_length=100, verbose_name='Parol')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Talaba qo\'shish (TTJ kesimida)'
        verbose_name_plural = 'Talaba qo\'shish (TTJ kesimida)'
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.pk:
            if not self.login:
                self.login = f"fakultet_{self.nom[:5].lower().replace(' ', '_')}"
            if not self.password:
                self.password = generate_password()
        super().save(*args, **kwargs)


# ==================== TTJ DAVOMAT ====================
class TTJ(models.Model):
    ism = models.CharField(max_length=100, verbose_name='Ism')
    familya = models.CharField(max_length=100, verbose_name='Familya')
    login = models.CharField(max_length=100, unique=True, verbose_name='Login')
    password = models.CharField(max_length=100, verbose_name='Parol')
    bino_raqami = models.IntegerField(choices=[(i, f'TTJ-{i}') for i in range(1, 11)], verbose_name='Bino raqami')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'TTJ_davomat'
        verbose_name_plural = 'TTJ_davomat'
        ordering = ['bino_raqami']

    def __str__(self):
        return f"{self.ism} {self.familya} (TTJ-{self.bino_raqami})"

    def save(self, *args, **kwargs):
        if not self.pk:
            if not self.login:
                self.login = f"ttj_{self.bino_raqami}_{self.ism.lower()}"
            if not self.password:
                self.password = generate_password()
        super().save(*args, **kwargs)


# ==================== QALQON GURUHI ====================
class QalqonGuruhi(models.Model):
    nom = models.CharField(max_length=100, unique=True, verbose_name='Guruh nomi')
    login = models.CharField(max_length=100, unique=True, verbose_name='Login')
    password = models.CharField(max_length=100, verbose_name='Parol')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Qalqon Guruhi'
        verbose_name_plural = 'Qalqon Guruhlari'
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.pk:
            if not self.login:
                self.login = f"qalqon_{self.nom[:5].lower()}"
            if not self.password:
                self.password = generate_password()
        super().save(*args, **kwargs)


# ==================== STATISTIKA FOYDALANUVCHI ====================
class StatistikaUser(models.Model):
    """Statistika paneliga kirish uchun foydalanuvchi"""
    ism = models.CharField(max_length=100, verbose_name='Ism')
    familya = models.CharField(max_length=100, verbose_name='Familya')
    login = models.CharField(max_length=100, unique=True, verbose_name='Login')
    password = models.CharField(max_length=100, verbose_name='Parol')
    faol = models.BooleanField(default=True, verbose_name='Faol')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Statistika Foydalanuvchi'
        verbose_name_plural = 'Statistika Foydalanuvchilar'
        ordering = ['familya', 'ism']

    def __str__(self):
        return f"{self.familya} {self.ism} ({self.login})"

    def save(self, *args, **kwargs):
        # Agar yangi yaratilayotgan bo'lsa, parol generatsiya qilish
        if not self.pk:
            if not self.password:
                self.password = generate_password()
        super().save(*args, **kwargs)


# ==================== TYUTOR (Fakultet ichida) ====================
class Tyutor(models.Model):
    fakultet = models.ForeignKey(Fakultet, on_delete=models.CASCADE, related_name='tyutorlar', verbose_name='Fakultet')
    ism = models.CharField(max_length=100, verbose_name='Ism')
    familya = models.CharField(max_length=100, verbose_name='Familya')
    telefon = models.CharField(max_length=20, blank=True, null=True, verbose_name='Telefon')

    class Meta:
        verbose_name = 'Tyutor'
        verbose_name_plural = 'Tyutorlar'
        ordering = ['familya', 'ism']

    def __str__(self):
        return f"{self.ism} {self.familya} ({self.fakultet})"


# ==================== TALABA ====================
class Talaba(models.Model):
    STATUS_CHOICES = [
        ('ruxsat_etilgan', 'Ruxsat etilgan'),
        ('ruxsat_etilmagan', 'Ruxsat etilmagan'),
    ]

    # Asosiy ma'lumotlar
    rasm = models.ImageField(upload_to='students/', blank=True, null=True, verbose_name='Rasm')
    ism = models.CharField(max_length=100, verbose_name='Ism')
    familya = models.CharField(max_length=100, verbose_name='Familya')
    otasining_ismi = models.CharField(max_length=100, verbose_name='Otasining ismi')

    # Fakultet va tyutor
    fakultet = models.CharField(max_length=200, verbose_name='Fakultet', help_text='Fakultet nomi (masalan: Energetika)')
    masul_tyutor = models.CharField(max_length=200, blank=True, null=True, verbose_name='Mas\'ul tyutor')
    kurs = models.IntegerField(choices=[(i, f'{i}-kurs') for i in range(1, 5)], default=1, verbose_name='Kurs')
    guruh = models.CharField(max_length=50, verbose_name='Guruh')

    # Yashash joyi
    ttj = models.IntegerField(choices=[(i, f'TTJ-{i}') for i in range(1, 11)], null=True, blank=True, verbose_name='TTJ raqami')
    qavat = models.IntegerField(verbose_name='Etaj (Qavat)')
    xona = models.IntegerField(verbose_name='Xona')

    # Status va qo'shimcha
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ruxsat_etilgan', verbose_name='Status')
    telefon = models.CharField(max_length=20, blank=True, null=True, verbose_name='Telefon raqami')
    ball = models.IntegerField(default=10, verbose_name='Ball', help_text='Talaba uchun ball (0-10)')
    izoh = models.TextField(blank=True, null=True, verbose_name='Izoh')

    # Vaqt
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Qo\'shilgan')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Yangilangan')

    class Meta:
        verbose_name = 'Talaba'
        verbose_name_plural = 'Talabalar'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.familya} {self.ism} - {self.guruh}"

    def get_full_name(self):
        return f"{self.familya} {self.ism} {self.otasining_ismi}"

    def get_address(self):
        return f"TTJ-{self.ttj}, {self.qavat}-qavat, {self.xona}-xona"
    
    def deduct_ball(self, amount=1):
        """Ball ajratish"""
        self.ball = max(0, self.ball - amount)
        self.save()
        return self.ball
    
    def reset_ball(self):
        """Ballni reset qilish (10 ga tiklash)"""
        self.ball = 10
        self.save()
        return self.ball


# ==================== TEKSHIRUV TARIXI ====================
class TekshiruvTarixi(models.Model):
    """Qalqon tekshiruvlari tarixi (1 kun saqlanadi)"""
    talaba = models.ForeignKey(Talaba, on_delete=models.CASCADE, related_name='tekshiruvlar', verbose_name='Talaba')
    qalqon = models.ForeignKey(QalqonGuruhi, on_delete=models.CASCADE, related_name='tekshiruvlar', verbose_name='Qalqon guruhi')
    kelgan_vaqt = models.DateTimeField(auto_now_add=True, verbose_name='Kelgan vaqt')
    status = models.CharField(max_length=20, choices=[('kirildi', 'Kirildi'), ('qaytarildi', 'Qaytarildi'), ('ball_ajratildi', 'Ball ajratildi')], verbose_name='Natija')
    izoh = models.TextField(blank=True, null=True, verbose_name='Izoh')
    
    class Meta:
        verbose_name = 'Tekshiruv tarixi'
        verbose_name_plural = 'Tekshiruv tarixi'
        ordering = ['-kelgan_vaqt']
        indexes = [
            models.Index(fields=['-kelgan_vaqt']),
        ]
    
    def __str__(self):
        return f"{self.talaba.get_full_name()} - {self.kelgan_vaqt.strftime('%d.%m.%Y %H:%M')}"


# ==================== TTJ DAVOMAT TARIXI ====================
class TTJDavomatTarixi(models.Model):
    """TTJ davomat tarixi"""
    talaba = models.ForeignKey(Talaba, on_delete=models.CASCADE, related_name='ttj_davomatlar', verbose_name='Talaba')
    ttj = models.ForeignKey(TTJ, on_delete=models.CASCADE, related_name='davomatlar', verbose_name='TTJ')
    sana = models.DateField(default=timezone.now, verbose_name='Sana')
    kelgan_vaqt = models.DateTimeField(auto_now_add=True, verbose_name='Kelgan vaqt')
    status = models.CharField(
        max_length=20, 
        choices=[
            ('kelgan', 'Kelgan'),
            ('kelmagan', 'Kelmagan'),
            ('kechikkan', 'Kechikkan'),
        ],
        default='kelgan',
        verbose_name='Davomat'
    )
    izoh = models.TextField(blank=True, null=True, verbose_name='Izoh')
    
    class Meta:
        verbose_name = 'TTJ Davomat'
        verbose_name_plural = 'TTJ Davomatlar'
        ordering = ['-sana', '-kelgan_vaqt']
        unique_together = [('talaba', 'sana')]  # Bir talaba bir kunda bir marta
        indexes = [
            models.Index(fields=['sana']),
            models.Index(fields=['-sana', 'status']),
        ]
    
    def __str__(self):
        return f"{self.talaba.get_full_name()} - {self.sana.strftime('%d.%m.%Y')} - {self.get_status_display()}"
