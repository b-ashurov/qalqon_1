#!/usr/bin/env python
"""
Barcha talabalarni o'chirish skripti
"""
import os
import django

# Django sozlamalarini yuklash
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'qalqon.settings')
django.setup()

from dormitory.models import Talaba

# Barcha talabalarni o'chirish
count = Talaba.objects.count()
print(f'Jami talabalar soni: {count}')

if count > 0:
    confirm = input(f'Rostdan ham barcha {count} ta talabani o\'chirib tashlamoqchimisiz? (ha/yoq): ')
    if confirm.lower() in ['ha', 'yes', 'y', 'h']:
        deleted_count, _ = Talaba.objects.all().delete()
        print(f'Muvaffaqiyatli o\'chirildi: {deleted_count} ta talaba')
    else:
        print('Operatsiya bekor qilindi.')
else:
    print('Bazada talabalar mavjud emas.')

