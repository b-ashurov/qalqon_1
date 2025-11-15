from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.db import models
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from datetime import timedelta
from django.http import JsonResponse
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.conf import settings
import base64
import os
import sys
import tempfile
import json
from .models import Fakultet, TTJ, QalqonGuruhi, Talaba, TekshiruvTarixi, StatistikaUser, TTJDavomatTarixi
from django.db.models import Count, Q, Avg, Sum
from django.http import HttpResponse
from datetime import datetime, timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList


def universal_login(request):
    """Umumiy login sahifasi - barcha foydalanuvchilar uchun"""
    if request.method == 'POST':
        login = request.POST.get('login')
        password = request.POST.get('password')

        # 1. Django admin user tekshirish
        user = authenticate(request, username=login, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('/admin/')

        # 2. Fakultet tekshirish
        try:
            fakultet = Fakultet.objects.get(login=login, password=password)
            request.session['fakultet_id'] = fakultet.id
            request.session['user_type'] = 'fakultet'
            return redirect('dormitory:fakultet_dashboard')
        except Fakultet.DoesNotExist:
            pass

        # 3. TTJ tekshirish
        try:
            ttj = TTJ.objects.get(login=login, password=password)
            request.session['ttj_id'] = ttj.id
            request.session['user_type'] = 'ttj'
            return redirect('dormitory:ttj_dashboard')
        except TTJ.DoesNotExist:
            pass

        # 4. Qalqon guruhi tekshirish
        try:
            qalqon = QalqonGuruhi.objects.get(login=login, password=password)
            request.session['qalqon_id'] = qalqon.id
            request.session['user_type'] = 'qalqon'
            return redirect('dormitory:qalqon_dashboard')
        except QalqonGuruhi.DoesNotExist:
            pass

        # 5. Statistika foydalanuvchi tekshirish
        try:
            stat_user = StatistikaUser.objects.get(login=login, faol=True)
            if stat_user.password == password:
                request.session['statistika_user_id'] = stat_user.id
                request.session['user_type'] = 'statistika'
                return redirect('dormitory:statistika_panel')
        except StatistikaUser.DoesNotExist:
            pass

        # Hech kim topilmasa
        messages.error(request, 'Login yoki parol noto\'g\'ri!')

    return render(request, 'dormitory/login.html')


def universal_logout(request):
    """Umumiy logout"""
    # Session tozalash
    if 'fakultet_id' in request.session:
        del request.session['fakultet_id']
    if 'ttj_id' in request.session:
        del request.session['ttj_id']
    if 'qalqon_id' in request.session:
        del request.session['qalqon_id']
    if 'statistika_user_id' in request.session:
        del request.session['statistika_user_id']
    if 'user_type' in request.session:
        del request.session['user_type']

    messages.success(request, 'Tizimdan muvaffaqiyatli chiqdingiz!')
    return redirect('dormitory:login')


# ==================== FAKULTET DASHBOARD ====================
def fakultet_dashboard(request):
    """Fakultet dashboard sahifasi"""
    fakultet_id = request.session.get('fakultet_id')
    if not fakultet_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    fakultet = get_object_or_404(Fakultet, id=fakultet_id)
    # TTJ raqamini olish - "Talaba qo'shish (TTJ kesimida)" panelidan kirilgan bo'lsa
    ttj_raqami = None
    if fakultet and fakultet.nom:
        try:
            # "1-TTJ" yoki "TTJ-1" formatidan raqamni ajratib olish
            nom_upper = fakultet.nom.upper().strip()
            if 'TTJ-' in nom_upper:
                ttj_str = nom_upper.replace('TTJ-', '').strip()
                ttj_raqami = int(ttj_str)
            elif '-TTJ' in nom_upper:
                ttj_str = nom_upper.replace('-TTJ', '').strip()
                ttj_raqami = int(ttj_str)
        except (ValueError, AttributeError):
            pass
    
    # Talabalarni filter qilish - TTJ raqami bo'yicha (fakultet nomi emas)
    # Faqat "Talaba qo'shish (TTJ kesimida)" panelidan kirilgan bo'lsa (ya'ni fakultet nomi "1-TTJ" formatida)
    if ttj_raqami:
        talabalar = Talaba.objects.filter(ttj=ttj_raqami)
    else:
        # Agar fakultet nomi TTJ formatida bo'lmasa (masalan "Energetika"), talabalar ko'rsatilmaydi
        talabalar = Talaba.objects.none()
    
    # Filter parametrlari
    tyutor_filter = request.GET.get('tyutor', '')
    kurs_filter = request.GET.get('kurs', '')
    guruh_filter = request.GET.get('guruh', '')
    status_filter = request.GET.get('status', '')
    search_query = request.GET.get('search', '')
    
    # Filter qo'llash
    if tyutor_filter:
        talabalar = talabalar.filter(masul_tyutor__icontains=tyutor_filter)
    if kurs_filter:
        talabalar = talabalar.filter(kurs=kurs_filter)
    if guruh_filter:
        talabalar = talabalar.filter(guruh__icontains=guruh_filter)
    if status_filter:
        talabalar = talabalar.filter(status=status_filter)
    if search_query:
        talabalar = talabalar.filter(
            models.Q(ism__icontains=search_query) |
            models.Q(familya__icontains=search_query) |
            models.Q(otasining_ismi__icontains=search_query) |
            models.Q(guruh__icontains=search_query) |
            models.Q(telefon__icontains=search_query)
        )
    
    # Statistikalar (filter qo'llashdan oldin)
    if ttj_raqami:
        all_talabalar = Talaba.objects.filter(ttj=ttj_raqami)
    else:
        # Agar fakultet nomi TTJ formatida bo'lmasa, talabalar yo'q
        all_talabalar = Talaba.objects.none()
    total_talabalar = all_talabalar.count()
    ruxsat_etilgan = all_talabalar.filter(status='ruxsat_etilgan').count()
    ruxsat_etilmagan = all_talabalar.filter(status='ruxsat_etilmagan').count()
    
    context = {
        'fakultet': fakultet,
        'talabalar': talabalar,
        'total_talabalar': total_talabalar,
        'ruxsat_etilgan': ruxsat_etilgan,
        'ruxsat_etilmagan': ruxsat_etilmagan,
        'tyutor_filter': tyutor_filter,
        'kurs_filter': kurs_filter,
        'guruh_filter': guruh_filter,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'dormitory/fakultet_dashboard.html', context)


def talaba_add(request):
    """Talaba qo'shish"""
    fakultet_id = request.session.get('fakultet_id')
    if not fakultet_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    fakultet = get_object_or_404(Fakultet, id=fakultet_id)
    
    if request.method == 'POST':
        try:
            # Ma'lumotlarni olish
            ism = request.POST.get('ism', '').strip()
            familya = request.POST.get('familya', '').strip()
            otasining_ismi = request.POST.get('otasining_ismi', '').strip()
            fakultet_nom = request.POST.get('fakultet_nom', '').strip()
            qavat = request.POST.get('qavat')
            xona = request.POST.get('xona')
            
            # TTJ raqamini olish - "Talaba qo'shish (TTJ kesimida)" panelidan kirilgan bo'lsa
            # Fakultet obyektining nomidan TTJ raqamini ajratib olish (masalan "1-TTJ" -> 1)
            ttj_raqami = None
            if fakultet and fakultet.nom:  # Fakultet obyekti mavjud va nomi bor
                try:
                    # "1-TTJ" yoki "TTJ-1" formatidan raqamni ajratib olish
                    nom_upper = fakultet.nom.upper().strip()
                    if 'TTJ-' in nom_upper:
                        # "TTJ-1" format
                        ttj_str = nom_upper.replace('TTJ-', '').strip()
                        ttj_raqami = int(ttj_str)
                    elif '-TTJ' in nom_upper:
                        # "1-TTJ" format
                        ttj_str = nom_upper.replace('-TTJ', '').strip()
                        ttj_raqami = int(ttj_str)
                except (ValueError, AttributeError):
                    pass
            
            # Validatsiya 1: Bir xil talabani ikki marta qo'shishni oldini olish
            duplicate_check = Talaba.objects.filter(
                fakultet=fakultet_nom,
                ism__iexact=ism,
                familya__iexact=familya,
                otasining_ismi__iexact=otasining_ismi
            )
            if duplicate_check.exists():
                messages.error(request, f'Bu talaba ({familya} {ism} {otasining_ismi}) allaqachon mavjud!')
                context = {'fakultet': fakultet}
                return render(request, 'dormitory/talaba_form.html', context)
            
            # Validatsiya 2: Xona to'ldirilganligini tekshirish
            if qavat and xona:
                try:
                    qavat_num = int(qavat)
                    xona_num = int(xona)
                except (ValueError, TypeError):
                    messages.error(request, 'Noto\'g\'ri qavat yoki xona raqami!')
                    context = {'fakultet': fakultet}
                    return render(request, 'dormitory/talaba_form.html', context)
            
            # Talabani yaratish
            talaba = Talaba.objects.create(
                fakultet=fakultet_nom,  # Fakultet shunchaki text ma'lumot
                ism=ism,
                familya=familya,
                otasining_ismi=otasining_ismi,
                kurs=request.POST.get('kurs'),
                guruh=request.POST.get('guruh'),
                masul_tyutor=request.POST.get('masul_tyutor', ''),
                ttj=ttj_raqami,  # TTJ raqami "Talaba qo'shish (TTJ kesimida)" panelidan olinadi
                qavat=qavat if qavat else None,
                xona=xona if xona else None,
                status=request.POST.get('status', 'ruxsat_etilgan'),
                telefon=request.POST.get('telefon', ''),
                izoh=request.POST.get('izoh', ''),
                rasm=request.FILES.get('rasm') if 'rasm' in request.FILES else None
            )
            messages.success(request, f'{talaba.get_full_name()} muvaffaqiyatli qo\'shildi!')
            return redirect('dormitory:fakultet_dashboard')
        except Exception as e:
            messages.error(request, f'Xatolik yuz berdi: {str(e)}')
    
    context = {
        'fakultet': fakultet,
    }
    return render(request, 'dormitory/talaba_form.html', context)


def talaba_edit(request, talaba_id):
    """Talaba tahrirlash"""
    fakultet_id = request.session.get('fakultet_id')
    if not fakultet_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    fakultet = get_object_or_404(Fakultet, id=fakultet_id)
    # TTJ raqamini olish - "Talaba qo'shish (TTJ kesimida)" panelidan kirilgan bo'lsa
    ttj_raqami = None
    if fakultet and fakultet.nom:
        try:
            # "1-TTJ" yoki "TTJ-1" formatidan raqamni ajratib olish
            nom_upper = fakultet.nom.upper().strip()
            if 'TTJ-' in nom_upper:
                ttj_str = nom_upper.replace('TTJ-', '').strip()
                ttj_raqami = int(ttj_str)
            elif '-TTJ' in nom_upper:
                ttj_str = nom_upper.replace('-TTJ', '').strip()
                ttj_raqami = int(ttj_str)
        except (ValueError, AttributeError):
            pass
    
    # Talabani olish - TTJ raqami bo'yicha filter qilish
    if ttj_raqami:
        talaba = get_object_or_404(Talaba, id=talaba_id, ttj=ttj_raqami)
    else:
        # Agar TTJ raqami topilmasa, faqat ID bo'yicha
        talaba = get_object_or_404(Talaba, id=talaba_id)
    
    if request.method == 'POST':
        try:
            # Ma'lumotlarni olish
            ism = request.POST.get('ism', '').strip()
            familya = request.POST.get('familya', '').strip()
            otasining_ismi = request.POST.get('otasining_ismi', '').strip()
            fakultet_nom = request.POST.get('fakultet_nom', '').strip()
            qavat = request.POST.get('qavat')
            xona = request.POST.get('xona')
            
            # TTJ raqamini olish - joriy talabaning TTJ raqamini saqlash yoki yangi TTJ raqamini olish
            # Agar "Talaba qo'shish (TTJ kesimida)" panelidan kirilgan bo'lsa, TTJ raqami avtomatik
            current_ttj = talaba.ttj if talaba.ttj else ttj_raqami
            
            # Validatsiya 1: Bir xil talabani ikki marta qo'shishni oldini olish (joriy talabani hisobga olmagan holda)
            duplicate_check = Talaba.objects.filter(
                fakultet=fakultet_nom if fakultet_nom else talaba.fakultet,
                ism__iexact=ism,
                familya__iexact=familya,
                otasining_ismi__iexact=otasining_ismi
            ).exclude(id=talaba.id)
            if duplicate_check.exists():
                messages.error(request, f'Bu talaba ({familya} {ism} {otasining_ismi}) allaqachon mavjud!')
                context = {'fakultet': fakultet, 'talaba': talaba}
                return render(request, 'dormitory/talaba_form.html', context)
            
            # Validatsiya 2: Xona to'ldirilganligini tekshirish (joriy talabani hisobga olmagan holda)
            if qavat and xona and current_ttj:
                try:
                    qavat_num = int(qavat)
                    xona_num = int(xona)
                    
                    # Agar xona o'zgartirilgan bo'lsa, yangi xonani tekshirish
                    if talaba.qavat != qavat_num or talaba.xona != xona_num:
                        # Shu xonada nechta talaba bor (joriy talabani hisobga olmagan holda)
                        xona_talabalar = Talaba.objects.filter(
                            ttj=current_ttj,
                            qavat=qavat_num,
                            xona=xona_num
                        ).exclude(id=talaba.id).count()
                        
                        if xona_talabalar >= 4:
                            messages.error(request, f'TTJ-{current_ttj}, {qavat_num}-qavat, {xona_num}-xona to\'liq! (4/4 talaba)')
                            context = {'fakultet': fakultet, 'talaba': talaba}
                            return render(request, 'dormitory/talaba_form.html', context)
                except (ValueError, TypeError):
                    messages.error(request, 'Noto\'g\'ri qavat yoki xona raqami!')
                    context = {'fakultet': fakultet, 'talaba': talaba}
                    return render(request, 'dormitory/talaba_form.html', context)
            
            # Talabani yangilash
            talaba.ism = ism
            talaba.familya = familya
            talaba.otasining_ismi = otasining_ismi
            talaba.fakultet = fakultet_nom if fakultet_nom else talaba.fakultet
            talaba.kurs = request.POST.get('kurs')
            talaba.guruh = request.POST.get('guruh')
            talaba.masul_tyutor = request.POST.get('masul_tyutor', '')
            talaba.ttj = current_ttj  # TTJ raqami o'zgarmaydi
            talaba.qavat = qavat if qavat else talaba.qavat
            talaba.xona = xona if xona else talaba.xona
            talaba.status = request.POST.get('status')
            talaba.telefon = request.POST.get('telefon', '')
            talaba.izoh = request.POST.get('izoh', '')
            if 'rasm' in request.FILES:
                talaba.rasm = request.FILES.get('rasm')
            talaba.save()
            messages.success(request, f'{talaba.get_full_name()} muvaffaqiyatli yangilandi!')
            return redirect('dormitory:fakultet_dashboard')
        except Exception as e:
            messages.error(request, f'Xatolik yuz berdi: {str(e)}')
    
    context = {
        'fakultet': fakultet,
        'talaba': talaba,
    }
    return render(request, 'dormitory/talaba_form.html', context)


def talaba_delete(request, talaba_id):
    """Talaba o'chirish"""
    fakultet_id = request.session.get('fakultet_id')
    if not fakultet_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    fakultet = get_object_or_404(Fakultet, id=fakultet_id)
    # TTJ raqamini olish - "Talaba qo'shish (TTJ kesimida)" panelidan kirilgan bo'lsa
    ttj_raqami = None
    if fakultet and fakultet.nom:
        try:
            # "1-TTJ" yoki "TTJ-1" formatidan raqamni ajratib olish
            nom_upper = fakultet.nom.upper().strip()
            if 'TTJ-' in nom_upper:
                ttj_str = nom_upper.replace('TTJ-', '').strip()
                ttj_raqami = int(ttj_str)
            elif '-TTJ' in nom_upper:
                ttj_str = nom_upper.replace('-TTJ', '').strip()
                ttj_raqami = int(ttj_str)
        except (ValueError, AttributeError):
            pass
    
    # Talabani olish - TTJ raqami bo'yicha filter qilish
    if ttj_raqami:
        talaba = get_object_or_404(Talaba, id=talaba_id, ttj=ttj_raqami)
    else:
        # Agar TTJ raqami topilmasa, faqat ID bo'yicha
        talaba = get_object_or_404(Talaba, id=talaba_id)
    
    if request.method == 'POST':
        talaba_nomi = talaba.get_full_name()
        talaba.delete()
        messages.success(request, f'{talaba_nomi} muvaffaqiyatli o\'chirildi!')
        return redirect('dormitory:fakultet_dashboard')
    
    context = {
        'fakultet': fakultet,
        'talaba': talaba,
    }
    return render(request, 'dormitory/talaba_delete.html', context)


# ==================== TTJ DASHBOARD ====================
def ttj_dashboard(request):
    """TTJ dashboard sahifasi - Davomat olish"""
    ttj_id = request.session.get('ttj_id')
    if not ttj_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    ttj = get_object_or_404(TTJ, id=ttj_id)
    talabalar = Talaba.objects.filter(ttj=ttj.bino_raqami, status='ruxsat_etilgan').order_by('qavat', 'xona', 'familya')
    
    # Filter parametrlari
    qavat_filter = request.GET.get('qavat', '')
    xona_filter = request.GET.get('xona', '')
    search_query = request.GET.get('search', '')
    
    # Filter qo'llash
    if qavat_filter:
        talabalar = talabalar.filter(qavat=qavat_filter)
    if xona_filter:
        talabalar = talabalar.filter(xona=xona_filter)
    if search_query:
        talabalar = talabalar.filter(
            models.Q(ism__icontains=search_query) |
            models.Q(familya__icontains=search_query) |
            models.Q(otasining_ismi__icontains=search_query) |
            models.Q(guruh__icontains=search_query)
        )
    
    # Bugungi sana
    today = timezone.now().date()
    
    # Bugungi davomat holati
    bugungi_davomat = {}
    if talabalar.exists():
        davomat_qilganlar = TTJDavomatTarixi.objects.filter(
            ttj=ttj,
            sana=today,
            talaba__in=talabalar
        ).select_related('talaba')
        
        for davomat in davomat_qilganlar:
            bugungi_davomat[davomat.talaba.id] = {
                'status': davomat.status,
                'vaqt': davomat.kelgan_vaqt
            }
    
    # Qavat bo'yicha guruhlash
    qavatlar_data = {}
    for talaba in talabalar:
        qavat = talaba.qavat
        if qavat not in qavatlar_data:
            qavatlar_data[qavat] = {}
        xona = talaba.xona
        if xona not in qavatlar_data[qavat]:
            qavatlar_data[qavat][xona] = []
        qavatlar_data[qavat][xona].append(talaba)
    
    # Bugungi davomat qilingan talabalar ro'yxati (koridor ko'rinishi uchun)
    bugungi_davomat_dict = {}
    davomat_qilganlar_all = TTJDavomatTarixi.objects.filter(
        ttj=ttj,
        sana=today
    ).select_related('talaba')
    
    for davomat in davomat_qilganlar_all:
        bugungi_davomat_dict[davomat.talaba.id] = davomat.status
    
    # Qavatlar ro'yxatini koridor ko'rinishida tayyorlash
    qavatlar_koridor_list = []
    for qavat_num in sorted(qavatlar_data.keys()):
        # Xonalarni toq/juft bo'yicha ajratish
        toq_xonalar = []  # Chap tomon (1, 3, 5, 7...)
        juft_xonalar = []  # O'ng tomon (2, 4, 6, 8...)
        
        for xona_num in sorted(qavatlar_data[qavat_num].keys()):
            talabalar_list = qavatlar_data[qavat_num][xona_num]
            
            # Har bir xonada 4 ta joy bor, bo'sh joylarni ham qo'shish
            xona_talabalar_items = []
            for i, talaba in enumerate(talabalar_list):
                # Bugungi davomat holati
                davomat_status = bugungi_davomat_dict.get(talaba.id, None)
                is_kelgan = davomat_status == 'kelgan'
                
                xona_talabalar_items.append({
                    'talaba': talaba,
                    'is_occupied': True,
                    'davomat_status': davomat_status,
                    'is_kelgan': is_kelgan,
                })
            
            # Bo'sh joylarni qo'shish (4 ta joy bo'lishi kerak)
            while len(xona_talabalar_items) < 4:
                xona_talabalar_items.append({
                    'talaba': None,
                    'is_occupied': False,
                    'davomat_status': None,
                    'is_kelgan': False,
                })
            
            xona_info = {
                'xona_num': xona_num,
                'talabalar': xona_talabalar_items,
                'occupied_count': len([t for t in xona_talabalar_items if t['is_occupied']]),
                'total_count': 4,
                'kelgan_count': len([t for t in xona_talabalar_items if t['is_kelgan']]),
            }
            
            if xona_num % 2 == 1:  # Toq raqam
                toq_xonalar.append(xona_info)
            else:  # Juft raqam
                juft_xonalar.append(xona_info)
        
        # Qavat statistikasi
        total_xonalar = len(toq_xonalar) + len(juft_xonalar)
        total_talabalar_qavat = sum(len([t for t in x['talabalar'] if t['is_occupied']]) for x in toq_xonalar + juft_xonalar)
        kelgan_talabalar_qavat = sum(x['kelgan_count'] for x in toq_xonalar + juft_xonalar)
        
        qavatlar_koridor_list.append({
            'qavat_num': qavat_num,
            'toq_xonalar': toq_xonalar,
            'juft_xonalar': juft_xonalar,
            'total_xonalar': total_xonalar,
            'total_talabalar': total_talabalar_qavat,
            'kelgan_talabalar': kelgan_talabalar_qavat,
        })
    
    # Qavatlar ro'yxati (tartibda) - eski format (filter uchun)
    qavatlar_list = []
    for qavat_num in sorted(qavatlar_data.keys()):
        xonalar_list = []
        for xona_num in sorted(qavatlar_data[qavat_num].keys()):
            xonalar_list.append({
                'xona_num': xona_num,
                'talabalar': qavatlar_data[qavat_num][xona_num]
            })
        qavatlar_list.append({
            'qavat_num': qavat_num,
            'xonalar': xonalar_list,
            'total': sum(len(x['talabalar']) for x in xonalar_list)
        })
    
    # Statistikalar
    total_talabalar = Talaba.objects.filter(ttj=ttj.bino_raqami, status='ruxsat_etilgan').count()
    bugungi_kelganlar = TTJDavomatTarixi.objects.filter(ttj=ttj, sana=today, status='kelgan').count()
    bugungi_kelmaganlar = TTJDavomatTarixi.objects.filter(ttj=ttj, sana=today, status='kelmagan').count()
    
    # Qavatlar ro'yxati (tugmalar uchun)
    qavat_numbers = sorted(set(talaba.qavat for talaba in Talaba.objects.filter(ttj=ttj.bino_raqami, status='ruxsat_etilgan')))
    
    # JavaScript uchun JSON formatida
    import json
    bugungi_davomat_json = json.dumps(bugungi_davomat_dict)
    
    context = {
        'ttj': ttj,
        'talabalar': talabalar,
        'qavatlar_list': qavatlar_list,
        'qavatlar_koridor_list': qavatlar_koridor_list,  # Koridor ko'rinishi uchun
        'qavat_numbers': qavat_numbers,
        'bugungi_davomat': bugungi_davomat,
        'bugungi_davomat_json': bugungi_davomat_json,
        'today': today,
        'total_talabalar': total_talabalar,
        'bugungi_kelganlar': bugungi_kelganlar,
        'bugungi_kelmaganlar': bugungi_kelmaganlar,
        'qavat_filter': qavat_filter,
        'xona_filter': xona_filter,
        'search_query': search_query,
    }
    return render(request, 'dormitory/ttj_dashboard.html', context)


def ttj_talaba_add(request):
    """TTJ panelida talaba qo'shish (TTJ avtomatik belgilanadi)"""
    ttj_id = request.session.get('ttj_id')
    if not ttj_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    ttj = get_object_or_404(TTJ, id=ttj_id)
    
    if request.method == 'POST':
        try:
            # Ma'lumotlarni olish
            ism = request.POST.get('ism', '').strip()
            familya = request.POST.get('familya', '').strip()
            otasining_ismi = request.POST.get('otasining_ismi', '').strip()
            fakultet_nom = request.POST.get('fakultet_nom', '').strip()
            qavat = request.POST.get('qavat')
            xona = request.POST.get('xona')
            
            # TTJ raqami - avtomatik belgilanadi (ttj.bino_raqami)
            ttj_raqami = ttj.bino_raqami
            
            # Validatsiya: Bir xil talabani ikki marta qo'shishni oldini olish
            duplicate_check = Talaba.objects.filter(
                fakultet=fakultet_nom,
                ism__iexact=ism,
                familya__iexact=familya,
                otasining_ismi__iexact=otasining_ismi
            )
            if duplicate_check.exists():
                messages.error(request, f'Bu talaba ({familya} {ism} {otasining_ismi}) allaqachon mavjud!')
                context = {'ttj': ttj}
                return render(request, 'dormitory/ttj_talaba_form.html', context)
            
            # Validatsiya: Xona to'ldirilganligini tekshirish
            if qavat and xona:
                try:
                    qavat_num = int(qavat)
                    xona_num = int(xona)
                    
                    # Shu xonada nechta talaba bor
                    xona_talabalar = Talaba.objects.filter(
                        ttj=ttj.bino_raqami,
                        qavat=qavat_num,
                        xona=xona_num
                    ).count()
                    
                    if xona_talabalar >= 4:
                        messages.error(request, f'TTJ-{ttj.bino_raqami}, {qavat_num}-qavat, {xona_num}-xona to\'liq! (4/4 talaba)')
                        context = {'ttj': ttj}
                        return render(request, 'dormitory/ttj_talaba_form.html', context)
                except (ValueError, TypeError):
                    messages.error(request, 'Noto\'g\'ri qavat yoki xona raqami!')
                    context = {'ttj': ttj}
                    return render(request, 'dormitory/ttj_talaba_form.html', context)
            
            # Talabani yaratish (TTJ avtomatik belgilanadi)
            talaba = Talaba.objects.create(
                fakultet=fakultet_nom,  # Fakultet shunchaki text ma'lumot
                ism=ism,
                familya=familya,
                otasining_ismi=otasining_ismi,
                kurs=request.POST.get('kurs'),
                guruh=request.POST.get('guruh'),
                masul_tyutor=request.POST.get('masul_tyutor', ''),
                ttj=ttj_raqami,  # TTJ avtomatik belgilanadi
                qavat=qavat,
                xona=xona,
                status=request.POST.get('status', 'ruxsat_etilgan'),
                telefon=request.POST.get('telefon', ''),
                izoh=request.POST.get('izoh', ''),
                rasm=request.FILES.get('rasm') if 'rasm' in request.FILES else None
            )
            messages.success(request, f'{talaba.get_full_name()} muvaffaqiyatli qo\'shildi!')
            return redirect('dormitory:ttj_dashboard')
        except Exception as e:
            messages.error(request, f'Xatolik yuz berdi: {str(e)}')
    
    context = {
        'ttj': ttj,
    }
    return render(request, 'dormitory/ttj_talaba_form.html', context)


def ttj_davomat_panel(request):
    """TTJ davomat paneli - Yuzni tanish orqali - Koridor ko'rinishida"""
    ttj_id = request.session.get('ttj_id')
    if not ttj_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    ttj = get_object_or_404(TTJ, id=ttj_id)
    today = timezone.now().date()
    
    # Statistikalar
    total_talabalar = Talaba.objects.filter(
        ttj=ttj.bino_raqami, 
        status='ruxsat_etilgan'
    ).count()
    
    bugungi_kelganlar = TTJDavomatTarixi.objects.filter(
        ttj=ttj,
        sana=today, 
        status='kelgan'
    ).count()
    
    bugungi_kelmaganlar = TTJDavomatTarixi.objects.filter(
        ttj=ttj,
        sana=today, 
        status='kelmagan'
    ).count()
    
    # Bugungi davomat qilingan talabalar ro'yxati
    bugungi_davomat = {}
    davomat_qilganlar = TTJDavomatTarixi.objects.filter(
        ttj=ttj,
        sana=today
    ).select_related('talaba')
    
    for davomat in davomat_qilganlar:
        bugungi_davomat[davomat.talaba.id] = davomat.status
    
    # Talabalar ro'yxati
    talabalar = Talaba.objects.filter(
        ttj=ttj.bino_raqami, 
        status='ruxsat_etilgan'
    ).order_by('qavat', 'xona')
    
    # Qavatlar bo'yicha guruhlash
    qavatlar_data = {}
    for talaba in talabalar:
        qavat = talaba.qavat
        xona = talaba.xona
        
        if qavat not in qavatlar_data:
            qavatlar_data[qavat] = {}
        
        if xona not in qavatlar_data[qavat]:
            qavatlar_data[qavat][xona] = []
        
        qavatlar_data[qavat][xona].append(talaba)
    
    # Qavatlar ro'yxatini tayyorlash
    qavatlar_list = []
    for qavat_num in sorted(qavatlar_data.keys()):
        # Xonalarni toq/juft bo'yicha ajratish
        toq_xonalar = []  # Chap tomon (1, 3, 5, 7...)
        juft_xonalar = []  # O'ng tomon (2, 4, 6, 8...)
        
        for xona_num in sorted(qavatlar_data[qavat_num].keys()):
            talabalar_list = qavatlar_data[qavat_num][xona_num]
            
            # Har bir xonada 4 ta joy bor, bo'sh joylarni ham qo'shish
            xona_talabalar_items = []
            for i, talaba in enumerate(talabalar_list):
                # Bugungi davomat holati
                davomat_status = bugungi_davomat.get(talaba.id, None)
                is_kelgan = davomat_status == 'kelgan'
                
                xona_talabalar_items.append({
                    'talaba': talaba,
                    'is_occupied': True,
                    'davomat_status': davomat_status,
                    'is_kelgan': is_kelgan,
                })
            
            # Bo'sh joylarni qo'shish (4 ta joy bo'lishi kerak)
            while len(xona_talabalar_items) < 4:
                xona_talabalar_items.append({
                    'talaba': None,
                    'is_occupied': False,
                    'davomat_status': None,
                    'is_kelgan': False,
                })
            
            xona_info = {
                'xona_num': xona_num,
                'talabalar': xona_talabalar_items,
                'occupied_count': len([t for t in xona_talabalar_items if t['is_occupied']]),
                'total_count': 4,
                'kelgan_count': len([t for t in xona_talabalar_items if t['is_kelgan']]),
            }
            
            if xona_num % 2 == 1:  # Toq raqam
                toq_xonalar.append(xona_info)
            else:  # Juft raqam
                juft_xonalar.append(xona_info)
        
        # Qavat statistikasi
        total_xonalar = len(toq_xonalar) + len(juft_xonalar)
        total_talabalar_qavat = sum(len([t for t in x['talabalar'] if t['is_occupied']]) for x in toq_xonalar + juft_xonalar)
        kelgan_talabalar_qavat = sum(x['kelgan_count'] for x in toq_xonalar + juft_xonalar)
        
        qavatlar_list.append({
            'qavat_num': qavat_num,
            'toq_xonalar': toq_xonalar,
            'juft_xonalar': juft_xonalar,
            'total_xonalar': total_xonalar,
            'total_talabalar': total_talabalar_qavat,
            'kelgan_talabalar': kelgan_talabalar_qavat,
        })
    
    # JavaScript uchun JSON formatida
    import json
    bugungi_davomat_json = json.dumps(bugungi_davomat)
    
    context = {
        'ttj': ttj,
        'today': today,
        'total_talabalar': total_talabalar,
        'bugungi_kelganlar': bugungi_kelganlar,
        'bugungi_kelmaganlar': bugungi_kelmaganlar,
        'qavatlar_list': qavatlar_list,
        'bugungi_davomat_json': bugungi_davomat_json,  # JavaScript uchun
    }
    return render(request, 'dormitory/ttj_davomat_panel.html', context)


def ttj_davomat_saqlash(request):
    """TTJ davomatni saqlash"""
    ttj_id = request.session.get('ttj_id')
    if not ttj_id:
        return JsonResponse({'error': 'Avval tizimga kiring!'}, status=403)
    
    ttj = get_object_or_404(TTJ, id=ttj_id)
    
    if request.method == 'POST':
        talaba_id = request.POST.get('talaba_id')
        status = request.POST.get('status')  # 'kelgan', 'kelmagan', 'kechikkan'
        izoh = request.POST.get('izoh', '')
        
        try:
            talaba = Talaba.objects.get(id=talaba_id, ttj=ttj.bino_raqami)
            today = timezone.now().date()
            
            # Agar oldin davomat qilingan bo'lsa, yangilash, aks holda yaratish
            davomat, created = TTJDavomatTarixi.objects.update_or_create(
                talaba=talaba,
                ttj=ttj,
                sana=today,
                defaults={
                    'status': status,
                    'izoh': izoh
                }
            )
            
            return JsonResponse({
                'success': True,
                'message': 'Davomat saqlandi!',
                'status': davomat.get_status_display(),
                'created': created
            })
        except Talaba.DoesNotExist:
            return JsonResponse({'error': 'Talaba topilmadi!'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Xatolik!'}, status=400)


def ttj_talaba_qidirish(request):
    """TTJ uchun talaba qidirish API"""
    ttj_id = request.session.get('ttj_id')
    if not ttj_id:
        return JsonResponse({'error': 'Avval tizimga kiring!'}, status=403)
    
    ttj = get_object_or_404(TTJ, id=ttj_id)
    query = request.GET.get('q', '').strip()
    
    if not query:
        return JsonResponse({'error': 'Qidiruv so\'rovi bo\'sh!'}, status=400)
    
    try:
        # Faqat shu TTJ'dagi talabalarni qidirish
        talabalar = Talaba.objects.filter(
            ttj=ttj.bino_raqami,
            status='ruxsat_etilgan'
        ).filter(
            models.Q(ism__icontains=query) |
            models.Q(familya__icontains=query) |
            models.Q(otasining_ismi__icontains=query) |
            models.Q(guruh__icontains=query) |
            models.Q(id__icontains=query)
        )[:10]  # Faqat birinchi 10 tasini qaytarish
        
        if talabalar.exists():
            talaba = talabalar.first()  # Birinchi topilganini qaytarish
            return JsonResponse({
                'success': True,
                'talaba': {
                    'id': talaba.id,
                    'full_name': talaba.get_full_name(),
                    'ism': talaba.ism,
                    'familya': talaba.familya,
                    'otasining_ismi': talaba.otasining_ismi,
                    'fakultet': talaba.fakultet,
                    'kurs': talaba.kurs,
                    'guruh': talaba.guruh,
                    'masul_tyutor': talaba.masul_tyutor or '',
                    'ttj': talaba.ttj,
                    'qavat': talaba.qavat,
                    'xona': talaba.xona,
                    'address': talaba.get_address(),
                    'status': talaba.status,
                    'telefon': talaba.telefon or '',
                    'izoh': talaba.izoh or '',
                    'ball': talaba.ball,
                    'rasm_url': talaba.rasm.url if talaba.rasm else None,
                }
            })
        else:
            return JsonResponse({'error': 'Talaba topilmadi!'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def ttj_face_recognition(request):
    """TTJ uchun yuz tanib olish API endpoint"""
    import logging
    import json
    import base64
    import tempfile
    import os
    import sys
    
    logger = logging.getLogger(__name__)
    
    # Session orqali autentifikatsiya tekshirish
    ttj_id = request.session.get('ttj_id')
    if not ttj_id:
        return JsonResponse({'error': 'Avval tizimga kiring!'}, status=403)
    
    ttj = get_object_or_404(TTJ, id=ttj_id)
    
    if request.method == 'POST':
        temp_file = None
        try:
            # Base64 formatdagi rasm olish (JSON dan)
            image_data = None
            
            try:
                if hasattr(request, 'body') and request.body:
                    data = json.loads(request.body.decode('utf-8'))
                    image_data = data.get('image', '')
            except json.JSONDecodeError:
                pass
            except Exception:
                pass
            
            if not image_data:
                image_data = request.POST.get('image', '')
            
            if not image_data:
                return JsonResponse({'error': 'Rasm yuborilmadi!'}, status=400)
            
            # Base64 dan rasmga o'tkazish
            if 'data:image' in image_data:
                image_data = image_data.split(',')[1]
            
            try:
                image_bytes = base64.b64decode(image_data)
            except Exception as e:
                return JsonResponse({'error': f'Rasm formatida xatolik: {str(e)}'}, status=400)
            
            # Vaqtinchalik fayl yaratish
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
            temp_file.write(image_bytes)
            temp_file.close()
            
            try:
                import tensorflow as tf
                import tf_keras
                if 'tf_keras' not in sys.modules:
                    sys.modules['tf_keras'] = tf_keras
                from deepface import DeepFace
            except ImportError:
                if temp_file and os.path.exists(temp_file.name):
                    os.unlink(temp_file.name)
                return JsonResponse({
                    'error': 'Face recognition kutubxonasi o\'rnatilmagan!',
                    'message': 'Iltimos, quyidagi buyruqni bajaring: pip install deepface opencv-python tensorflow'
                }, status=500)
            
            # Faqat shu TTJ'dagi talabalarni tekshirish
            talabalar = Talaba.objects.filter(
                ttj=ttj.bino_raqami,
                rasm__isnull=False
            ).exclude(rasm='').filter(status='ruxsat_etilgan')
            
            if talabalar.count() == 0:
                if temp_file and os.path.exists(temp_file.name):
                    os.unlink(temp_file.name)
                return JsonResponse({
                    'error': 'Hech qanday talaba rasmi topilmadi!',
                    'message': 'Iltimos, avval talabalarga rasm yuklang.'
                }, status=404)
            
            matched_talaba = None
            best_match = None
            best_distance = 1.0
            
            # Barcha talabalarni tekshirib, eng yaxshi mos keluvchisini topish
            for talaba in talabalar:
                if talaba.rasm:
                    try:
                        talaba_rasm_path = talaba.rasm.path
                        
                        try:
                            result = DeepFace.verify(
                                img1_path=temp_file.name,
                                img2_path=talaba_rasm_path,
                                model_name='ArcFace',
                                enforce_detection=False,
                                distance_metric='cosine',
                                detector_backend='opencv'
                            )
                        except Exception:
                            try:
                                result = DeepFace.verify(
                                    img1_path=temp_file.name,
                                    img2_path=talaba_rasm_path,
                                    model_name='VGG-Face',
                                    enforce_detection=False,
                                    distance_metric='cosine',
                                    detector_backend='opencv'
                                )
                            except Exception:
                                result = DeepFace.verify(
                                    img1_path=temp_file.name,
                                    img2_path=talaba_rasm_path,
                                    model_name='Facenet',
                                    enforce_detection=False,
                                    distance_metric='cosine',
                                    detector_backend='opencv'
                                )
                        
                        distance = result.get('distance', 1.0)
                        verified = result.get('verified', False)
                        
                        if distance < best_distance:
                            best_distance = distance
                            best_match = talaba
                        
                        if distance < 0.30:
                            matched_talaba = talaba
                            break
                        elif verified and distance < 0.45:
                            matched_talaba = talaba
                            break
                        elif distance < 0.50:
                            if not matched_talaba or distance < best_distance:
                                matched_talaba = talaba
                    except Exception:
                        continue
            
            if temp_file and os.path.exists(temp_file.name):
                os.unlink(temp_file.name)
            
            if not matched_talaba and best_match:
                if best_distance < 0.55:
                    matched_talaba = best_match
            
            if matched_talaba:
                return JsonResponse({
                    'success': True,
                    'talaba': {
                        'id': matched_talaba.id,
                        'full_name': matched_talaba.get_full_name(),
                        'ism': matched_talaba.ism,
                        'familya': matched_talaba.familya,
                        'otasining_ismi': matched_talaba.otasining_ismi,
                        'fakultet': matched_talaba.fakultet,
                        'kurs': matched_talaba.kurs,
                        'guruh': matched_talaba.guruh,
                        'masul_tyutor': matched_talaba.masul_tyutor or '',
                        'ttj': matched_talaba.ttj,
                        'qavat': matched_talaba.qavat,
                        'xona': matched_talaba.xona,
                        'address': matched_talaba.get_address(),
                        'status': matched_talaba.status,
                        'telefon': matched_talaba.telefon or '',
                        'izoh': matched_talaba.izoh or '',
                        'ball': matched_talaba.ball,
                        'rasm_url': matched_talaba.rasm.url if matched_talaba.rasm else None,
                    }
                })
            else:
                return JsonResponse({'error': 'Yuz tanib olinmadi! Iltimos, qo\'lda qidiring.'}, status=404)
                    
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            logger.error(f'TTJ Face recognition: Umumiy xatolik: {str(e)}\n{error_detail}')
            
            if 'temp_file' in locals() and temp_file and os.path.exists(temp_file.name):
                try:
                    os.unlink(temp_file.name)
                except:
                    pass
            
            return JsonResponse({'error': f'Xatolik yuz berdi: {str(e)}'}, status=500)
    
    return JsonResponse({'error': 'Xatolik!'}, status=400)


def ttj_davomat_tarix(request):
    """TTJ davomat tarixi - Bir kun oldingi davomat ko'rinishi"""
    ttj_id = request.session.get('ttj_id')
    if not ttj_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    ttj = get_object_or_404(TTJ, id=ttj_id)
    
    # Bir kun oldingi sana
    yesterday = timezone.now().date() - timedelta(days=1)
    
    # Talabalar ro'yxati
    talabalar = Talaba.objects.filter(
        ttj=ttj.bino_raqami, 
        status='ruxsat_etilgan'
    ).order_by('qavat', 'xona')
    
    # Bir kun oldingi davomat holati
    kecha_davomat = {}
    davomat_qilganlar = TTJDavomatTarixi.objects.filter(
        ttj=ttj,
        sana=yesterday
    ).select_related('talaba')
    
    for davomat in davomat_qilganlar:
        kecha_davomat[davomat.talaba.id] = davomat.status
    
    # Qavatlar bo'yicha guruhlash
    qavatlar_data = {}
    for talaba in talabalar:
        qavat = talaba.qavat
        xona = talaba.xona
        
        if qavat not in qavatlar_data:
            qavatlar_data[qavat] = {}
        
        if xona not in qavatlar_data[qavat]:
            qavatlar_data[qavat][xona] = []
        
        qavatlar_data[qavat][xona].append(talaba)
    
    # Qavatlar ro'yxatini koridor ko'rinishida tayyorlash
    qavatlar_koridor_list = []
    for qavat_num in sorted(qavatlar_data.keys()):
        toq_xonalar = []
        juft_xonalar = []
        
        for xona_num in sorted(qavatlar_data[qavat_num].keys()):
            talabalar_list = qavatlar_data[qavat_num][xona_num]
            
            xona_talabalar_items = []
            for talaba in talabalar_list:
                # Bir kun oldingi davomat holati
                davomat_status = kecha_davomat.get(talaba.id, None)
                # Tarix panelida: kelganlar yashil, qolganlar qizil
                is_kelgan = davomat_status == 'kelgan'
                
                xona_talabalar_items.append({
                    'talaba': talaba,
                    'is_occupied': True,
                    'davomat_status': davomat_status,
                    'is_kelgan': is_kelgan,
                })
            
            # Bo'sh joylarni qo'shish
            while len(xona_talabalar_items) < 4:
                xona_talabalar_items.append({
                    'talaba': None,
                    'is_occupied': False,
                    'davomat_status': None,
                    'is_kelgan': False,
                })
            
            xona_info = {
                'xona_num': xona_num,
                'talabalar': xona_talabalar_items,
                'occupied_count': len([t for t in xona_talabalar_items if t['is_occupied']]),
                'total_count': 4,
                'kelgan_count': len([t for t in xona_talabalar_items if t['is_kelgan']]),
            }
            
            if xona_num % 2 == 1:
                toq_xonalar.append(xona_info)
            else:
                juft_xonalar.append(xona_info)
        
        total_xonalar = len(toq_xonalar) + len(juft_xonalar)
        total_talabalar_qavat = sum(len([t for t in x['talabalar'] if t['is_occupied']]) for x in toq_xonalar + juft_xonalar)
        kelgan_talabalar_qavat = sum(x['kelgan_count'] for x in toq_xonalar + juft_xonalar)
        
        qavatlar_koridor_list.append({
            'qavat_num': qavat_num,
            'toq_xonalar': toq_xonalar,
            'juft_xonalar': juft_xonalar,
            'total_xonalar': total_xonalar,
            'total_talabalar': total_talabalar_qavat,
            'kelgan_talabalar': kelgan_talabalar_qavat,
        })
    
    # Statistikalar
    total_talabalar = talabalar.count()
    kecha_kelganlar = len([k for k in kecha_davomat.values() if k == 'kelgan'])
    kecha_kelmaganlar = total_talabalar - kecha_kelganlar
    
    # JavaScript uchun JSON formatida
    import json
    kecha_davomat_json = json.dumps(kecha_davomat)
    
    context = {
        'ttj': ttj,
        'yesterday': yesterday,
        'qavatlar_koridor_list': qavatlar_koridor_list,
        'total_talabalar': total_talabalar,
        'kecha_kelganlar': kecha_kelganlar,
        'kecha_kelmaganlar': kecha_kelmaganlar,
        'kecha_davomat_json': kecha_davomat_json,
    }
    return render(request, 'dormitory/ttj_davomat_tarix.html', context)


# ==================== QALQON DASHBOARD ====================
def qalqon_dashboard(request):
    """Qalqon guruhi dashboard sahifasi"""
    qalqon_id = request.session.get('qalqon_id')
    if not qalqon_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    qalqon = get_object_or_404(QalqonGuruhi, id=qalqon_id)
    talabalar = Talaba.objects.all()
    
    # Umumiy statistikalar
    total_talabalar = talabalar.count()
    ruxsat_etilgan = talabalar.filter(status='ruxsat_etilgan').count()
    ruxsat_etilmagan = talabalar.filter(status='ruxsat_etilmagan').count()
    
    # TTJ bo'yicha taqsimot
    ttj_stat = {}
    for talaba in talabalar.filter(status='ruxsat_etilgan'):
        ttj = talaba.ttj
        if ttj not in ttj_stat:
            ttj_stat[ttj] = 0
        ttj_stat[ttj] += 1
    
    context = {
        'qalqon': qalqon,
        'total_talabalar': total_talabalar,
        'ruxsat_etilgan': ruxsat_etilgan,
        'ruxsat_etilmagan': ruxsat_etilmagan,
        'ttj_stat': ttj_stat,
    }
    return render(request, 'dormitory/qalqon_dashboard.html', context)


# ==================== QALQON TEKSHIRUV PANELI ====================
def qalqon_tekshiruv(request):
    """Qalqon tekshiruv paneli - kamera orqali yuz tanib olish"""
    qalqon_id = request.session.get('qalqon_id')
    if not qalqon_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    qalqon = get_object_or_404(QalqonGuruhi, id=qalqon_id)
    
    context = {
        'qalqon': qalqon,
    }
    return render(request, 'dormitory/qalqon_tekshiruv.html', context)


def qalqon_talaba_tekshiruv(request, talaba_id):
    """Talaba tekshiruv natijasi"""
    qalqon_id = request.session.get('qalqon_id')
    if not qalqon_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    qalqon = get_object_or_404(QalqonGuruhi, id=qalqon_id)
    talaba = get_object_or_404(Talaba, id=talaba_id)
    
    context = {
        'qalqon': qalqon,
        'talaba': talaba,
    }
    return render(request, 'dormitory/qalqon_talaba_tekshiruv.html', context)


def qalqon_talaba_natija(request, talaba_id):
    """Talaba tekshiruv natijasini saqlash"""
    qalqon_id = request.session.get('qalqon_id')
    if not qalqon_id:
        return JsonResponse({'error': 'Avval tizimga kiring!'}, status=403)
    
    qalqon = get_object_or_404(QalqonGuruhi, id=qalqon_id)
    talaba = get_object_or_404(Talaba, id=talaba_id)
    
    if request.method == 'POST':
        status = request.POST.get('status')  # 'kirildi' yoki 'ball_ajratildi'
        izoh = request.POST.get('izoh', '')
        
        # Agar ball ajratilsa, talaba balini kamaytirish
        if status == 'ball_ajratildi':
            talaba.deduct_ball(1)  # 1 ball ajratish
            izoh = izoh or f"Ball ajratildi. Qolgan ball: {talaba.ball}"
        
        # Tarixga yozish
        TekshiruvTarixi.objects.create(
            talaba=talaba,
            qalqon=qalqon,
            status=status,
            izoh=izoh
        )
        
        return JsonResponse({
            'success': True, 
            'message': 'Natija saqlandi!',
            'qolgan_ball': talaba.ball
        })
    
    return JsonResponse({'error': 'Xatolik!'}, status=400)


def qalqon_talaba_qidirish(request):
    """Talabani ID yoki ism bo'yicha qidirish (API endpoint)"""
    qalqon_id = request.session.get('qalqon_id')
    if not qalqon_id:
        return JsonResponse({'error': 'Avval tizimga kiring!'}, status=403)
    
    search_query = request.GET.get('q', '')
    if not search_query:
        return JsonResponse({'error': 'Qidiruv so\'rovi bo\'sh!'}, status=400)
    
    # Talabani qidirish (ID yoki ism/familiya bo'yicha)
    try:
        # Avval ID bo'yicha tekshiramiz
        if search_query.isdigit():
            talaba = Talaba.objects.get(id=int(search_query))
        else:
            # Keyin ism/familiya bo'yicha
            talaba = Talaba.objects.filter(
                models.Q(ism__icontains=search_query) |
                models.Q(familya__icontains=search_query) |
                models.Q(otasining_ismi__icontains=search_query)
            ).first()
        
        if talaba:
            return JsonResponse({
                'success': True,
                'talaba': {
                    'id': talaba.id,
                    'full_name': talaba.get_full_name(),
                    'ism': talaba.ism,
                    'familya': talaba.familya,
                    'otasining_ismi': talaba.otasining_ismi,
                    'fakultet': talaba.fakultet,
                    'kurs': talaba.kurs,
                    'guruh': talaba.guruh,
                    'masul_tyutor': talaba.masul_tyutor or '',
                    'ttj': talaba.ttj,
                    'qavat': talaba.qavat,
                    'xona': talaba.xona,
                    'address': talaba.get_address(),
                    'status': talaba.status,
                    'telefon': talaba.telefon or '',
                    'izoh': talaba.izoh or '',
                    'ball': talaba.ball,
                    'rasm_url': talaba.rasm.url if talaba.rasm else None,
                }
            })
        else:
            return JsonResponse({'error': 'Talaba topilmadi!'}, status=404)
            
    except Talaba.DoesNotExist:
        return JsonResponse({'error': 'Talaba topilmadi!'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def qalqon_tarix(request):
    """Qalqon tekshiruvlar tarixi (1 kunlik)"""
    qalqon_id = request.session.get('qalqon_id')
    if not qalqon_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:login')
    
    qalqon = get_object_or_404(QalqonGuruhi, id=qalqon_id)
    
    # 1 kunlik tarix
    bir_kun_oldin = timezone.now() - timedelta(days=1)
    tarix = TekshiruvTarixi.objects.filter(
        qalqon=qalqon,
        kelgan_vaqt__gte=bir_kun_oldin
    ).select_related('talaba').order_by('-kelgan_vaqt')
    
    # Statistikalar
    kirildi_count = tarix.filter(status='kirildi').count()
    ball_ajratildi_count = tarix.filter(status='ball_ajratildi').count()
    
    # Eski ma'lumotlarni o'chirish (1 kundan eski)
    eski_maqlumotlar = TekshiruvTarixi.objects.filter(
        qalqon=qalqon,
        kelgan_vaqt__lt=bir_kun_oldin
    )
    eski_maqlumotlar.delete()
    
    context = {
        'qalqon': qalqon,
        'tarix': tarix,
        'kirildi_count': kirildi_count,
        'ball_ajratildi_count': ball_ajratildi_count,
    }
    return render(request, 'dormitory/qalqon_tarix.html', context)


@csrf_exempt
def qalqon_face_recognition(request):
    """Yuz tanib olish API endpoint"""
    import logging
    logger = logging.getLogger(__name__)
    
    # Session orqali autentifikatsiya tekshirish
    qalqon_id = request.session.get('qalqon_id')
    if not qalqon_id:
        return JsonResponse({'error': 'Avval tizimga kiring!'}, status=403)
    
    if request.method == 'POST':
        temp_file = None
        try:
            # Base64 formatdagi rasm olish (JSON dan)
            image_data = None
            
            try:
                # JSON body ni o'qish
                if hasattr(request, 'body') and request.body:
                    data = json.loads(request.body.decode('utf-8'))
                    image_data = data.get('image', '')
                    logger.info('Face recognition: JSON dan rasm olingan')
            except json.JSONDecodeError as e:
                logger.error(f'Face recognition: JSON decode xatolik: {str(e)}')
            except Exception as e:
                logger.error(f'Face recognition: JSON o\'qish xatolik: {str(e)}')
            
            # Agar JSON dan topilmasa, POST dan olamiz (fallback)
            if not image_data:
                image_data = request.POST.get('image', '')
                if image_data:
                    logger.info('Face recognition: POST dan rasm olingan')
            
            if not image_data:
                logger.error('Face recognition: Rasm yuborilmadi')
                return JsonResponse({'error': 'Rasm yuborilmadi!'}, status=400)
            
            logger.info(f'Face recognition: Rasm olingan, uzunligi: {len(image_data)}')
            
            # Base64 dan rasmga o'tkazish
            if 'data:image' in image_data:
                image_data = image_data.split(',')[1]
            
            try:
                image_bytes = base64.b64decode(image_data)
                logger.info(f'Face recognition: Base64 decode qilindi, rasm hajmi: {len(image_bytes)} bytes')
            except Exception as e:
                logger.error(f'Face recognition: Base64 decode xatolik: {str(e)}')
                return JsonResponse({'error': f'Rasm formatida xatolik: {str(e)}'}, status=400)
            
            # Vaqtinchalik fayl yaratish
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
            temp_file.write(image_bytes)
            temp_file.close()
            logger.info(f'Face recognition: Vaqtinchalik fayl yaratildi: {temp_file.name}')
            
            try:
                # TensorFlow va tf-keras ni birinchi o'rnatish
                import tensorflow as tf
                
                # tf_keras ni aniq import qilish (retinaface uchun)
                import tf_keras
                
                # tf_keras ni sys.modules ga qo'shish (retinaface uchun)
                if 'tf_keras' not in sys.modules:
                    sys.modules['tf_keras'] = tf_keras
                    
                logger.info(f'Face recognition: TensorFlow {tf.__version__}, tf_keras import qilindi')
                
                # DeepFace bilan tanib olish
                from deepface import DeepFace
                logger.info('Face recognition: DeepFace import qilindi')
            except ImportError as e:
                # DeepFace o'rnatilmagan bo'lsa
                if temp_file and os.path.exists(temp_file.name):
                    os.unlink(temp_file.name)
                logger.error(f'Face recognition: DeepFace import xatolik: {str(e)}')
                return JsonResponse({
                    'error': 'Face recognition kutubxonasi o\'rnatilmagan!',
                    'message': 'Iltimos, quyidagi buyruqni bajaring: pip install deepface opencv-python tensorflow'
                }, status=500)
            
            # Barcha talabalarni tekshirish
            talabalar = Talaba.objects.filter(rasm__isnull=False).exclude(rasm='')
            logger.info(f'Face recognition: {talabalar.count()} ta talaba rasmlari topildi')
            
            if talabalar.count() == 0:
                if temp_file and os.path.exists(temp_file.name):
                    os.unlink(temp_file.name)
                return JsonResponse({
                    'error': 'Hech qanday talaba rasmi topilmadi!',
                    'message': 'Iltimos, avval talabalarga rasm yuklang.'
                }, status=404)
            
            matched_talaba = None
            best_match = None
            best_distance = 1.0
            
            # Barcha talabalarni tekshirib, eng yaxshi mos keluvchisini topish
            for talaba in talabalar:
                if talaba.rasm:
                    try:
                        # Talaba rasmini olish
                        talaba_rasm_path = talaba.rasm.path
                        logger.debug(f'Face recognition: Talaba {talaba.id} rasm bilan solishtirilmoqda')
                        
                        # Tanib olish - bir nechta usulni sinab ko'rish
                        # Avval ArcFace bilan sinab ko'ramiz
                        try:
                            result = DeepFace.verify(
                                img1_path=temp_file.name,
                                img2_path=talaba_rasm_path,
                                model_name='ArcFace',
                                enforce_detection=False,
                                distance_metric='cosine',
                                detector_backend='opencv'
                            )
                        except Exception as e:
                            # Agar ArcFace ishlamasa, VGG-Face sinab ko'ramiz
                            logger.debug(f'ArcFace xatolik, VGG-Face sinab ko\'rilmoqda: {str(e)}')
                            try:
                                result = DeepFace.verify(
                                    img1_path=temp_file.name,
                                    img2_path=talaba_rasm_path,
                                    model_name='VGG-Face',
                                    enforce_detection=False,
                                    distance_metric='cosine',
                                    detector_backend='opencv'
                                )
                            except Exception as e2:
                                # Agar VGG-Face ham ishlamasa, Facenet sinab ko'ramiz
                                logger.debug(f'VGG-Face ham xatolik, Facenet sinab ko\'rilmoqda: {str(e2)}')
                                result = DeepFace.verify(
                                    img1_path=temp_file.name,
                                    img2_path=talaba_rasm_path,
                                    model_name='Facenet',
                                    enforce_detection=False,
                                    distance_metric='cosine',
                                    detector_backend='opencv'
                                )
                        
                        distance = result.get('distance', 1.0)
                        verified = result.get('verified', False)
                        
                        logger.debug(f'Face recognition: Talaba {talaba.id} - distance: {distance:.4f}, verified: {verified}')
                        
                        # Eng yaxshi mos keluvchini saqlash (distance eng kichik bo'lishi kerak)
                        if distance < best_distance:
                            best_distance = distance
                            best_match = talaba
                        
                        # Front va rear kamera farqini hisobga olgan holda threshold ni biroz oshirish
                        # Cosine distance: qancha kichik bo'lsa, shuncha yaxshi mos keladi
                        # Threshold ni front/rear kamera va turli modellar uchun moslashtirish
                        
                        # 1. Yuqori moslik - darhol qabul qilinadi
                        if distance < 0.30:
                            matched_talaba = talaba
                            logger.info(f'Face recognition: Talaba topildi (yuqori moslik) - {talaba.get_full_name()} (distance: {distance:.4f})')
                            break
                        
                        # 2. Yaxshi moslik - verified True bo'lsa qabul qilinadi
                        elif verified and distance < 0.45:
                            matched_talaba = talaba
                            logger.info(f'Face recognition: Talaba topildi - {talaba.get_full_name()} (distance: {distance:.4f}, verified: {verified})')
                            break
                        
                        # 3. O'rtacha moslik - front/rear kamera farqi uchun
                        elif distance < 0.50:
                            # Agar hali best_match yo'q bo'lsa yoki bu yanada yaxshi bo'lsa
                            if not matched_talaba or distance < best_distance:
                                matched_talaba = talaba
                                logger.info(f'Face recognition: Talaba topildi (front/rear kamera farqi bilan) - {talaba.get_full_name()} (distance: {distance:.4f})')
                                # break qilmaymiz, balki barcha talabalarni tekshirib eng yaxshisini topamiz
                    except Exception as e:
                        # Biror talaba bilan mos kelmasa, davom etamiz
                        logger.debug(f'Face recognition: Talaba {talaba.id} bilan solishtirishda xatolik: {str(e)}')
                        continue
            
            # Vaqtinchalik faylni o'chirish
            if temp_file and os.path.exists(temp_file.name):
                os.unlink(temp_file.name)
            
            # Agar aniq mos keluvchi topilmasa, lekin eng yaxshi moslik qabul qilinadigan bo'lsa
            if not matched_talaba and best_match:
                # Threshold ni 0.55 ga oshirish - front/rear kamera farqi uchun
                if best_distance < 0.55:
                    matched_talaba = best_match
                    logger.info(f'Face recognition: Talaba topildi (best match, front/rear kamera farqi bilan) - {best_match.get_full_name()} (distance: {best_distance:.4f})')
                else:
                    logger.info(f'Face recognition: Eng yaxshi moslik ham threshold dan oshib ketdi: {best_distance:.4f}')
            
            if matched_talaba:
                return JsonResponse({
                    'success': True,
                    'talaba': {
                        'id': matched_talaba.id,
                        'full_name': matched_talaba.get_full_name(),
                        'ism': matched_talaba.ism,
                        'familya': matched_talaba.familya,
                        'otasining_ismi': matched_talaba.otasining_ismi,
                        'fakultet': matched_talaba.fakultet,
                        'kurs': matched_talaba.kurs,
                        'guruh': matched_talaba.guruh,
                        'masul_tyutor': matched_talaba.masul_tyutor or '',
                        'ttj': matched_talaba.ttj,
                        'qavat': matched_talaba.qavat,
                        'xona': matched_talaba.xona,
                        'address': matched_talaba.get_address(),
                        'status': matched_talaba.status,
                    'telefon': matched_talaba.telefon or '',
                    'izoh': matched_talaba.izoh or '',
                    'ball': matched_talaba.ball,
                    'rasm_url': matched_talaba.rasm.url if matched_talaba.rasm else None,
                }
            })
            else:
                logger.info('Face recognition: Hech qanday talaba topilmadi')
                return JsonResponse({'error': 'Yuz tanib olinmadi! Iltimos, qo\'lda qidiring.'}, status=404)
                    
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            logger.error(f'Face recognition: Umumiy xatolik: {str(e)}\n{error_detail}')
            
            # Vaqtinchalik faylni o'chirish (agar yaratilgan bo'lsa)
            if 'temp_file' in locals() and temp_file and os.path.exists(temp_file.name):
                try:
                    os.unlink(temp_file.name)
                except:
                    pass
            
                    return JsonResponse({
                        'error': f'Xatolik: {str(e)}',
                        'detail': error_detail if settings.DEBUG else None
                    }, status=500)
            
            return JsonResponse({'error': 'Faqat POST metod qabul qilinadi!'}, status=405)


def talaba_ball_reset(request, talaba_id):
    """Talaba balini reset qilish (10 ga tiklash)"""
    fakultet_id = request.session.get('fakultet_id')
    if not fakultet_id:
        return JsonResponse({'error': 'Avval tizimga kiring!'}, status=403)
    
    fakultet = get_object_or_404(Fakultet, id=fakultet_id)
    # TTJ raqamini olish - "Talaba qo'shish (TTJ kesimida)" panelidan kirilgan bo'lsa
    ttj_raqami = None
    if fakultet and fakultet.nom:
        try:
            # "1-TTJ" yoki "TTJ-1" formatidan raqamni ajratib olish
            nom_upper = fakultet.nom.upper().strip()
            if 'TTJ-' in nom_upper:
                ttj_str = nom_upper.replace('TTJ-', '').strip()
                ttj_raqami = int(ttj_str)
            elif '-TTJ' in nom_upper:
                ttj_str = nom_upper.replace('-TTJ', '').strip()
                ttj_raqami = int(ttj_str)
        except (ValueError, AttributeError):
            pass
    
    # Talabani olish - TTJ raqami bo'yicha filter qilish
    if ttj_raqami:
        talaba = get_object_or_404(Talaba, id=talaba_id, ttj=ttj_raqami)
    else:
        # Agar TTJ raqami topilmasa, faqat ID bo'yicha
        talaba = get_object_or_404(Talaba, id=talaba_id)
    
    if request.method == 'POST':
        talaba.reset_ball()
        messages.success(request, f'{talaba.get_full_name()} bali 10 ga tiklandi!')
        return JsonResponse({
            'success': True,
            'message': f'Ball 10 ga tiklandi!',
            'new_ball': talaba.ball
        })
    
    return JsonResponse({'error': 'Xatolik!'}, status=400)


def statistika_login(request):
    """Statistika paneliga kirish"""
    if request.method == 'POST':
        login = request.POST.get('login')
        password = request.POST.get('password')
        
        try:
            stat_user = StatistikaUser.objects.get(login=login, faol=True)
            if stat_user.password == password:
                request.session['statistika_user_id'] = stat_user.id
                messages.success(request, f'Xush kelibsiz, {stat_user.familya} {stat_user.ism}!')
                return redirect('dormitory:statistika_panel')
            else:
                messages.error(request, 'Noto\'g\'ri parol!')
        except StatistikaUser.DoesNotExist:
            messages.error(request, 'Foydalanuvchi topilmadi!')
        
        return redirect('dormitory:statistika_login')
    
    # Agar allaqachon kirgan bo'lsa, statistika paneliga yuborish
    if request.session.get('statistika_user_id'):
        return redirect('dormitory:statistika_panel')
    
    return render(request, 'dormitory/statistika_login.html')


def statistika_logout(request):
    """Statistika panelidan chiqish"""
    if 'statistika_user_id' in request.session:
        del request.session['statistika_user_id']
    messages.success(request, 'Muvaffaqiyatli chiqildi!')
    return redirect('dormitory:statistika_login')


def statistika_panel(request):
    """Umumiy statistika paneli"""
    # Session tekshirish
    statistika_user_id = request.session.get('statistika_user_id')
    if not statistika_user_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:statistika_login')
    
    try:
        statistika_user = StatistikaUser.objects.get(id=statistika_user_id, faol=True)
    except StatistikaUser.DoesNotExist:
        messages.error(request, 'Foydalanuvchi topilmadi!')
        return redirect('dormitory:statistika_login')
    
    # Umumiy statistika
    total_talabalar = Talaba.objects.count()
    ruxsat_etilgan = Talaba.objects.filter(status='ruxsat_etilgan').count()
    ruxsat_etilmagan = Talaba.objects.filter(status='ruxsat_etilmagan').count()
    
    # Ball statistika
    zero_ball = Talaba.objects.filter(ball=0).count()
    low_ball = Talaba.objects.filter(ball__lte=3, ball__gt=0).count()  # 1-3 ball
    high_ball = Talaba.objects.filter(ball__gt=3).count()  # 4+ ball
    
    # 0 ball talabalar ro'yxati
    zero_ball_talabalar = Talaba.objects.filter(ball=0).order_by('-updated_at')
    
    # 3 tadan kam ball talabalar ro'yxati
    low_ball_talabalar = Talaba.objects.filter(ball__lte=3, ball__gt=0).order_by('ball', '-updated_at')
    
    # Fakultet bo'yicha statistika (o'rtacha ball olib tashlandi)
    # Endi fakultet CharField bo'lgani uchun, Talaba modelidagi fakultet maydoni bo'yicha guruhlaymiz
    from django.db.models import Count, Q
    fakultet_stats_raw = Talaba.objects.values('fakultet').annotate(
        talabalar_soni=Count('id'),
        ruxsat_etilgan_soni=Count('id', filter=Q(status='ruxsat_etilgan')),
        ruxsat_etilmagan_soni=Count('id', filter=Q(status='ruxsat_etilmagan')),
        zero_ball_soni=Count('id', filter=Q(ball=0)),
        low_ball_soni=Count('id', filter=Q(ball__lte=3, ball__gt=0)),
    ).order_by('fakultet')
    
    # Dictionary formatiga o'tkazamiz
    fakultet_stats = []
    for stat in fakultet_stats_raw:
        fakultet_stats.append({
            'nom': stat['fakultet'] if stat['fakultet'] else 'Noma\'lum',
            'talabalar_soni': stat['talabalar_soni'],
            'ruxsat_etilgan_soni': stat['ruxsat_etilgan_soni'],
            'ruxsat_etilmagan_soni': stat['ruxsat_etilmagan_soni'],
            'zero_ball_soni': stat['zero_ball_soni'],
            'low_ball_soni': stat['low_ball_soni'],
        })
    
    # TTJ bo'yicha statistika (o'rtacha ball olib tashlandi)
    # "Talaba qo'shish (TTJ kesimida)" bo'limida ko'rsatilgan TTJ'lar bo'yicha statistika
    # Bu bo'limda Fakultet modeli ishlatiladi (nom maydoni "1-TTJ", "3-TTJ" formatida)
    ttj_stats = []
    # Fakultet modelidan TTJ raqamlarini olish (nom maydoni "1-TTJ" yoki "3-TTJ" formatida)
    fakultet_ttjlar = Fakultet.objects.filter(nom__icontains='TTJ').order_by('nom')
    for fakultet in fakultet_ttjlar:
        # "1-TTJ" yoki "3-TTJ" formatidan raqamni ajratib olish
        ttj_raqami = None
        try:
            nom_upper = fakultet.nom.upper().strip()
            if 'TTJ-' in nom_upper:
                ttj_str = nom_upper.replace('TTJ-', '').strip()
                ttj_raqami = int(ttj_str)
            elif '-TTJ' in nom_upper:
                ttj_str = nom_upper.replace('-TTJ', '').strip()
                ttj_raqami = int(ttj_str)
        except (ValueError, AttributeError):
            continue  # Agar raqam ajratib bo'lmasa, o'tkazib yuborish
        
        if ttj_raqami:
            talabalar = Talaba.objects.filter(ttj=ttj_raqami)
            ttj_stats.append({
                'ttj_num': ttj_raqami,
                'total': talabalar.count(),
                'ruxsat_etilgan': talabalar.filter(status='ruxsat_etilgan').count(),
                'ruxsat_etilmagan': talabalar.filter(status='ruxsat_etilmagan').count(),
                'zero_ball': talabalar.filter(ball=0).count(),
                'low_ball': talabalar.filter(ball__lte=3, ball__gt=0).count(),
            })
    
    # Kurs bo'yicha statistika (o'rtacha ball olib tashlandi)
    kurs_stats = []
    for kurs in range(1, 5):
        talabalar = Talaba.objects.filter(kurs=kurs)
        kurs_stats.append({
            'kurs': kurs,
            'total': talabalar.count(),
            'zero_ball': talabalar.filter(ball=0).count(),
            'low_ball': talabalar.filter(ball__lte=3, ball__gt=0).count(),
        })
    
    # TTJ bo'yicha davomat statistikasi (oxirgi 7 kun)
    # "Talaba qo'shish (TTJ kesimida)" bo'limida ko'rsatilgan TTJ'lar bo'yicha statistika
    end_date = timezone.now()
    start_date = end_date - timedelta(days=7)
    
    ttj_davomat = []
    # Fakultet modelidan TTJ raqamlarini olish (nom maydoni "1-TTJ" yoki "3-TTJ" formatida)
    fakultet_ttjlar_davomat = Fakultet.objects.filter(nom__icontains='TTJ').order_by('nom')
    for fakultet in fakultet_ttjlar_davomat:
        # "1-TTJ" yoki "3-TTJ" formatidan raqamni ajratib olish
        ttj_raqami = None
        try:
            nom_upper = fakultet.nom.upper().strip()
            if 'TTJ-' in nom_upper:
                ttj_str = nom_upper.replace('TTJ-', '').strip()
                ttj_raqami = int(ttj_str)
            elif '-TTJ' in nom_upper:
                ttj_str = nom_upper.replace('-TTJ', '').strip()
                ttj_raqami = int(ttj_str)
        except (ValueError, AttributeError):
            continue  # Agar raqam ajratib bo'lmasa, o'tkazib yuborish
        
        if ttj_raqami:
            talabalar = Talaba.objects.filter(ttj=ttj_raqami)
            # Oxirgi 7 kun ichida kirishlar
            kirishlar = TekshiruvTarixi.objects.filter(
                talaba__ttj=ttj_raqami,
                status='kirildi',
                kelgan_vaqt__gte=start_date
            ).count()
            # Oxirgi 7 kun ichida ball ajratilganlar
            ball_ajratilganlar = TekshiruvTarixi.objects.filter(
                talaba__ttj=ttj_raqami,
                status='ball_ajratildi',
                kelgan_vaqt__gte=start_date
            ).count()
            
            ttj_davomat.append({
                'ttj_num': ttj_raqami,
                'total_talabalar': talabalar.count(),
                'kirishlar': kirishlar,
                'ball_ajratilganlar': ball_ajratilganlar,
                'foiz': round((kirishlar / talabalar.count() * 100) if talabalar.count() > 0 else 0, 1),
            })
    
    # Haftalik statistika (oxirgi 4 hafta)
    haftalik_stats = []
    for hafta_num in range(1, 5):
        # Hafta boshlanishi va oxiri
        # Hafta 1 = eng yaqin hafta (bugundan 7 kun oldin - bugun)
        # Hafta 2 = 8-14 kun oldin
        # Hafta 3 = 15-21 kun oldin
        # Hafta 4 = 22-28 kun oldin
        end_date = timezone.now() - timedelta(weeks=hafta_num-1, days=0)
        start_date = end_date - timedelta(days=7)
        
        # Haftalik ma'lumotlar
        haftalik_tekshiruvlar = TekshiruvTarixi.objects.filter(
            kelgan_vaqt__gte=start_date,
            kelgan_vaqt__lt=end_date
        )
        haftalik_kirishlar = haftalik_tekshiruvlar.filter(status='kirildi').count()
        haftalik_ball_ajratilganlar = haftalik_tekshiruvlar.filter(status='ball_ajratildi').count()
        haftalik_qaytarilganlar = haftalik_tekshiruvlar.filter(status='qaytarildi').count()
        
        # TTJ davomat
        haftalik_davomat = TTJDavomatTarixi.objects.filter(
            sana__gte=start_date.date(),
            sana__lt=end_date.date()
        )
        haftalik_kelganlar = haftalik_davomat.filter(status='kelgan').count()
        haftalik_kelmaganlar = haftalik_davomat.filter(status='kelmagan').count()
        haftalik_kechikkanlar = haftalik_davomat.filter(status='kechikkan').count()
        
        # Bu haftada tekshirilgan talabalar soni
        haftalik_tekshirilgan_talabalar = Talaba.objects.filter(
            tekshiruvlar__kelgan_vaqt__gte=start_date,
            tekshiruvlar__kelgan_vaqt__lt=end_date
        ).distinct().count()
        
        haftalik_stats.append({
            'hafta_num': hafta_num,
            'start_date': start_date,
            'end_date': end_date,
            'jami_tekshiruvlar': haftalik_tekshiruvlar.count(),
            'kirishlar': haftalik_kirishlar,
            'ball_ajratilganlar': haftalik_ball_ajratilganlar,
            'qaytarilganlar': haftalik_qaytarilganlar,
            'jami_davomat': haftalik_davomat.count(),
            'kelganlar': haftalik_kelganlar,
            'kelmaganlar': haftalik_kelmaganlar,
            'kechikkanlar': haftalik_kechikkanlar,
            'tekshirilgan_talabalar': haftalik_tekshirilgan_talabalar,
        })
    
    context = {
        # Umumiy
        'total_talabalar': total_talabalar,
        'ruxsat_etilgan': ruxsat_etilgan,
        'ruxsat_etilmagan': ruxsat_etilmagan,
        
        # Ball statistika
        'zero_ball': zero_ball,
        'low_ball': low_ball,
        'high_ball': high_ball,
        'zero_ball_talabalar': zero_ball_talabalar,
        'low_ball_talabalar': low_ball_talabalar,
        
        # Fakultet, TTJ, Kurs statistikasi
        'fakultet_stats': fakultet_stats,
        'ttj_stats': ttj_stats,
        'kurs_stats': kurs_stats,
        
        # TTJ davomat
        'ttj_davomat': ttj_davomat,
        
        # Haftalik statistika
        'haftalik_stats': haftalik_stats,
        
        # Foydalanuvchi
        'statistika_user': statistika_user,
    }
    
    return render(request, 'dormitory/statistika_panel.html', context)


def ttj_jonli_holati(request):
    """TTJ jonli holatini ko'rsatish - qavatlar va xonalar xaritasi"""
    # Session tekshirish
    statistika_user_id = request.session.get('statistika_user_id')
    if not statistika_user_id:
        messages.error(request, 'Avval tizimga kiring!')
        return redirect('dormitory:statistika_login')
    
    try:
        statistika_user = StatistikaUser.objects.get(id=statistika_user_id, faol=True)
    except StatistikaUser.DoesNotExist:
        messages.error(request, 'Foydalanuvchi topilmadi!')
        return redirect('dormitory:statistika_login')
    
    # TTJ tanlash
    selected_ttj = request.GET.get('ttj', None)
    
    # Barcha TTJlar ro'yxati (statistika bilan)
    # "Talaba qo'shish (TTJ kesimida)" bo'limida ko'rsatilgan TTJ'lar bo'yicha statistika
    ttj_list = []
    # Fakultet modelidan TTJ raqamlarini olish (nom maydoni "1-TTJ" yoki "3-TTJ" formatida)
    fakultet_ttjlar_jonli = Fakultet.objects.filter(nom__icontains='TTJ').order_by('nom')
    for fakultet in fakultet_ttjlar_jonli:
        # "1-TTJ" yoki "3-TTJ" formatidan raqamni ajratib olish
        ttj_num = None
        try:
            nom_upper = fakultet.nom.upper().strip()
            if 'TTJ-' in nom_upper:
                ttj_str = nom_upper.replace('TTJ-', '').strip()
                ttj_num = int(ttj_str)
            elif '-TTJ' in nom_upper:
                ttj_str = nom_upper.replace('-TTJ', '').strip()
                ttj_num = int(ttj_str)
        except (ValueError, AttributeError):
            continue  # Agar raqam ajratib bo'lmasa, o'tkazib yuborish
        
        if not ttj_num:
            continue
        talabalar = Talaba.objects.filter(ttj=ttj_num)
        ruxsat_etilgan = talabalar.filter(status='ruxsat_etilgan').count()
        ruxsat_etilmagan = talabalar.filter(status='ruxsat_etilmagan').count()
        # Qavatlar soni
        qavatlar_soni = talabalar.values('qavat').distinct().count()
        # Xonalar soni
        xonalar_soni = talabalar.values('qavat', 'xona').distinct().count()
        # To'ldirilgan xonalar
        toliq_xonalar = 0
        for qavat in talabalar.values('qavat').distinct():
            for xona in talabalar.filter(qavat=qavat['qavat']).values('xona').distinct():
                xona_talabalar = talabalar.filter(qavat=qavat['qavat'], xona=xona['xona']).count()
                if xona_talabalar >= 4:
                    toliq_xonalar += 1
        
        ttj_list.append({
            'ttj_num': ttj_num,
            'total_talabalar': talabalar.count(),
            'ruxsat_etilgan': ruxsat_etilgan,
            'ruxsat_etilmagan': ruxsat_etilmagan,
            'qavatlar_soni': qavatlar_soni,
            'xonalar_soni': xonalar_soni,
            'toliq_xonalar': toliq_xonalar,
        })
    
    context = {
        'statistika_user': statistika_user,
        'ttj_list': ttj_list,
        'selected_ttj': selected_ttj,
    }
    
    # Agar TTJ tanlangan bo'lsa, qavatlar va xonalar ma'lumotlarini to'plash
    if selected_ttj:
        try:
            ttj_num = int(selected_ttj)
            talabalar = Talaba.objects.filter(ttj=ttj_num).order_by('qavat', 'xona')
            
            # Qavatlar bo'yicha guruhlash
            qavatlar_data = {}
            for talaba in talabalar:
                qavat = talaba.qavat
                xona = talaba.xona
                
                if qavat not in qavatlar_data:
                    qavatlar_data[qavat] = {}
                
                if xona not in qavatlar_data[qavat]:
                    qavatlar_data[qavat][xona] = []
                
                qavatlar_data[qavat][xona].append(talaba)
            
            # Qavatlar ro'yxatini tayyorlash
            qavatlar_list = []
            for qavat_num in sorted(qavatlar_data.keys()):
                # Xonalarni toq/juft bo'yicha ajratish
                toq_xonalar = []  # Chap tomon (1, 3, 5, 7...)
                juft_xonalar = []  # O'ng tomon (2, 4, 6, 8...)
                
                for xona_num in sorted(qavatlar_data[qavat_num].keys()):
                    talabalar_list = qavatlar_data[qavat_num][xona_num]
                    # Har bir xonada 4 ta joy bor, bo'sh joylarni ham qo'shish
                    xona_talabalar = []
                    for talaba in talabalar_list:
                        xona_talabalar.append({
                            'talaba': talaba,
                            'is_occupied': True
                        })
                    
                    # Bo'sh joylarni qo'shish (4 ta joygacha)
                    while len(xona_talabalar) < 4:
                        xona_talabalar.append({
                            'talaba': None,
                            'is_occupied': False
                        })
                    
                    xona_info = {
                        'xona_num': xona_num,
                        'talabalar': xona_talabalar,
                        'occupied_count': len(talabalar_list),
                        'total_count': 4
                    }
                    
                    if xona_num % 2 == 1:  # Toq raqamlar
                        toq_xonalar.append(xona_info)
                    else:  # Juft raqamlar
                        juft_xonalar.append(xona_info)
                
                qavatlar_list.append({
                    'qavat_num': qavat_num,
                    'toq_xonalar': toq_xonalar,
                    'juft_xonalar': juft_xonalar,
                    'total_xonalar': len(toq_xonalar) + len(juft_xonalar),
                    'total_talabalar': sum(x['occupied_count'] for x in toq_xonalar + juft_xonalar)
                })
            
            context.update({
                'ttj_num': ttj_num,
                'qavatlar_list': qavatlar_list,
                'total_talabalar': talabalar.count(),
            })
            
        except (ValueError, TypeError):
            messages.error(request, 'Noto\'g\'ri TTJ raqami!')
            return redirect('dormitory:ttj_jonli_holati')
    
    return render(request, 'dormitory/ttj_jonli_holati.html', context)


def statistika_excel_export(request, export_type='all'):
    """Statistika ma'lumotlarini Excel formatda eksport qilish"""
    statistika_user_id = request.session.get('statistika_user_id')
    if not statistika_user_id:
        return HttpResponse('Unauthorized', status=403)
    
    try:
        statistika_user = StatistikaUser.objects.get(id=statistika_user_id, faol=True)
    except StatistikaUser.DoesNotExist:
        return HttpResponse('Unauthorized', status=403)
    
    # Sana va vaqt
    now = timezone.now()
    sana_vaqt = now.strftime('%d.%m.%Y %H:%M')
    sana_vaqt_short = now.strftime('%Y%m%d_%H%M%S')
    
    # Workbook yaratish
    wb = Workbook()
    
    # Border styles
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Helper funksiya - sheet'ga header qo'shish
    def add_sheet_header(ws, title, row=1):
        ws.cell(row=row, column=1, value=title).font = Font(bold=True, size=14, color="FFFFFF")
        ws.cell(row=row, column=1).fill = PatternFill(start_color="667EEA", end_color="764BA2", fill_type="solid")
        ws.merge_cells(f'A{row}:D{row}')
        ws.cell(row=row+1, column=1, value=f"Sana va vaqt: {sana_vaqt}").font = Font(size=10, italic=True)
        ws.cell(row=row+1, column=1).alignment = Alignment(horizontal="left")
        return row + 3
    
    # Barcha statistikalar
    if export_type == 'all' or export_type == 'zero_ball':
        # 0 ball talabalar
        ws = wb.active
        ws.title = "0 Ball Talabalar"
        
        # Header va sana
        current_row = add_sheet_header(ws, "0 Ball Talabalar Ro'yxati")
        
        zero_ball_talabalar = Talaba.objects.filter(ball=0).order_by('-updated_at')
        
        # Jadval header
        headers = ['#', 'F.I.O', 'Fakultet', 'Kurs', 'Guruh', 'TTJ', 'Qavat', 'Xona', 'Status', 'Telefon', 'Mas\'ul Tyutor', 'Oxirgi yangilanish']
        header_row = current_row
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.fill = PatternFill(start_color="DC3545", end_color="DC3545", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border
        
        # Data
        for idx, talaba in enumerate(zero_ball_talabalar, start=header_row+1):
            ws.cell(row=idx, column=1, value=idx-header_row).border = thin_border
            ws.cell(row=idx, column=2, value=talaba.get_full_name()).border = thin_border
            ws.cell(row=idx, column=3, value=talaba.fakultet).border = thin_border
            ws.cell(row=idx, column=4, value=f"{talaba.kurs}-kurs").border = thin_border
            ws.cell(row=idx, column=5, value=talaba.guruh).border = thin_border
            ws.cell(row=idx, column=6, value=f"TTJ-{talaba.ttj}").border = thin_border
            ws.cell(row=idx, column=7, value=talaba.qavat).border = thin_border
            ws.cell(row=idx, column=8, value=talaba.xona).border = thin_border
            ws.cell(row=idx, column=9, value=talaba.get_status_display()).border = thin_border
            ws.cell(row=idx, column=10, value=talaba.telefon or '-').border = thin_border
            ws.cell(row=idx, column=11, value=talaba.masul_tyutor or '-').border = thin_border
            ws.cell(row=idx, column=12, value=talaba.updated_at.strftime('%d.%m.%Y %H:%M')).border = thin_border
        
        # Column width
        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 25
        for col in range(3, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 18
    
    if export_type == 'all' or export_type == 'low_ball':
        # 1-3 ball talabalar
        ws = wb.create_sheet(title="1-3 Ball Talabalar")
        
        # Header va sana
        current_row = add_sheet_header(ws, "1-3 Ball Talabalar Ro'yxati")
        
        low_ball_talabalar = Talaba.objects.filter(ball__lte=3, ball__gt=0).order_by('ball', '-updated_at')
        
        # Jadval header
        headers = ['#', 'F.I.O', 'Ball', 'Fakultet', 'Kurs', 'Guruh', 'TTJ', 'Qavat', 'Xona', 'Status', 'Telefon', 'Mas\'ul Tyutor', 'Oxirgi yangilanish']
        header_row = current_row
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.fill = PatternFill(start_color="FFC107", end_color="FFC107", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border
        
        # Data
        for idx, talaba in enumerate(low_ball_talabalar, start=header_row+1):
            ws.cell(row=idx, column=1, value=idx-header_row).border = thin_border
            ws.cell(row=idx, column=2, value=talaba.get_full_name()).border = thin_border
            ball_cell = ws.cell(row=idx, column=3, value=talaba.ball)
            ball_cell.border = thin_border
            if talaba.ball == 1:
                ball_cell.fill = PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")
            elif talaba.ball == 2:
                ball_cell.fill = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")
            else:
                ball_cell.fill = PatternFill(start_color="FFD700", end_color="FFD700", fill_type="solid")
            ws.cell(row=idx, column=4, value=talaba.fakultet).border = thin_border
            ws.cell(row=idx, column=5, value=f"{talaba.kurs}-kurs").border = thin_border
            ws.cell(row=idx, column=6, value=talaba.guruh).border = thin_border
            ws.cell(row=idx, column=7, value=f"TTJ-{talaba.ttj}").border = thin_border
            ws.cell(row=idx, column=8, value=talaba.qavat).border = thin_border
            ws.cell(row=idx, column=9, value=talaba.xona).border = thin_border
            ws.cell(row=idx, column=10, value=talaba.get_status_display()).border = thin_border
            ws.cell(row=idx, column=11, value=talaba.telefon or '-').border = thin_border
            ws.cell(row=idx, column=12, value=talaba.masul_tyutor or '-').border = thin_border
            ws.cell(row=idx, column=13, value=talaba.updated_at.strftime('%d.%m.%Y %H:%M')).border = thin_border
        
        # Column width
        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 25
        ws.column_dimensions['C'].width = 8
        for col in range(4, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 18
    
    if export_type == 'all':
        # Umumiy statistika
        ws = wb.create_sheet(title="Umumiy Statistika", index=0)
        
        total_talabalar = Talaba.objects.count()
        ruxsat_etilgan = Talaba.objects.filter(status='ruxsat_etilgan').count()
        ruxsat_etilmagan = Talaba.objects.filter(status='ruxsat_etilmagan').count()
        zero_ball = Talaba.objects.filter(ball=0).count()
        low_ball = Talaba.objects.filter(ball__lte=3, ball__gt=0).count()
        high_ball = Talaba.objects.filter(ball__gt=3).count()
        
        # Sarlavha
        current_row = add_sheet_header(ws, "Yotoqxona Boshqaruv Tizimi - Umumiy Statistika")
        
        # Statistika jadvali
        stats_data = [
            ['Ko\'rsatkich', 'Qiymat'],
            ['Jami talabalar', total_talabalar],
            ['Ruxsat etilgan', ruxsat_etilgan],
            ['Ruxsat etilmagan', ruxsat_etilmagan],
            ['0 ball talabalar', zero_ball],
            ['1-3 ball talabalar', low_ball],
            ['4+ ball talabalar', high_ball],
        ]
        
        stats_start_row = current_row
        for idx, (label, value) in enumerate(stats_data, start=stats_start_row):
            # Header
            if idx == stats_start_row:
                cell1 = ws.cell(row=idx, column=1, value=label)
                cell2 = ws.cell(row=idx, column=2, value=value)
                cell1.font = Font(bold=True, size=12, color="FFFFFF")
                cell2.font = Font(bold=True, size=12, color="FFFFFF")
                cell1.fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
                cell2.fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
            else:
                cell1 = ws.cell(row=idx, column=1, value=label)
                cell2 = ws.cell(row=idx, column=2, value=value)
                cell1.font = Font(bold=True, size=11)
                cell2.font = Font(size=11)
            cell1.border = thin_border
            cell2.border = thin_border
            cell1.alignment = Alignment(horizontal="left", vertical="center")
            cell2.alignment = Alignment(horizontal="center", vertical="center")
        
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        
        # Pie chart - Ball statistikasi
        chart_row = stats_start_row + len(stats_data) + 3
        pie = PieChart()
        pie.title = "Ball Statistikasi"
        pie.height = 10
        pie.width = 15
        
        # 0 ball (row+4), 1-3 ball (row+5), 4+ ball (row+6)
        labels = Reference(ws, min_col=1, min_row=stats_start_row+4, max_row=stats_start_row+6)
        data = Reference(ws, min_col=2, min_row=stats_start_row+4, max_row=stats_start_row+6)
        pie.add_data(data, titles_from_data=False)
        pie.set_categories(labels)
        pie.dataLabels = DataLabelList()
        pie.dataLabels.showPercent = True
        
        ws.add_chart(pie, f"D{chart_row}")
        
        # TTJ davomat
        ws = wb.create_sheet(title="TTJ Davomat (7 kun)")
        
        # Header va sana
        current_row = add_sheet_header(ws, "TTJ Davomat Statistikasi (Oxirgi 7 kun)")
        
        end_date = timezone.now()
        start_date = end_date - timedelta(days=7)
        
        headers = ['TTJ', 'Jami talabalar', 'Kirishlar (7 kun)', 'Ball ajratilgan (7 kun)', 'Davomat %', 'Davomat (raqam)']
        header_row = current_row
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border
        
        data_start_row = header_row + 1
        row = data_start_row
        # "Talaba qo'shish (TTJ kesimida)" bo'limida ko'rsatilgan TTJ'lar bo'yicha statistika
        # Fakultet modelidan TTJ raqamlarini olish (nom maydoni "1-TTJ" yoki "3-TTJ" formatida)
        fakultet_ttjlar_excel = Fakultet.objects.filter(nom__icontains='TTJ').order_by('nom')
        for fakultet in fakultet_ttjlar_excel:
            # "1-TTJ" yoki "3-TTJ" formatidan raqamni ajratib olish
            ttj_num = None
            try:
                nom_upper = fakultet.nom.upper().strip()
                if 'TTJ-' in nom_upper:
                    ttj_str = nom_upper.replace('TTJ-', '').strip()
                    ttj_num = int(ttj_str)
                elif '-TTJ' in nom_upper:
                    ttj_str = nom_upper.replace('-TTJ', '').strip()
                    ttj_num = int(ttj_str)
            except (ValueError, AttributeError):
                continue  # Agar raqam ajratib bo'lmasa, o'tkazib yuborish
            
            if not ttj_num:
                continue
            talabalar = Talaba.objects.filter(ttj=ttj_num)
            kirishlar = TekshiruvTarixi.objects.filter(
                talaba__ttj=ttj_num,
                status='kirildi',
                kelgan_vaqt__gte=start_date
            ).count()
            ball_ajratilganlar = TekshiruvTarixi.objects.filter(
                talaba__ttj=ttj_num,
                status='ball_ajratildi',
                kelgan_vaqt__gte=start_date
            ).count()
            foiz = round((kirishlar / talabalar.count() * 100) if talabalar.count() > 0 else 0, 1)
            
            ws.cell(row=row, column=1, value=f"TTJ-{ttj_num}").border = thin_border
            ws.cell(row=row, column=2, value=talabalar.count()).border = thin_border
            ws.cell(row=row, column=3, value=kirishlar).border = thin_border
            ws.cell(row=row, column=4, value=ball_ajratilganlar).border = thin_border
            ws.cell(row=row, column=5, value=f"{foiz}%").border = thin_border
            ws.cell(row=row, column=6, value=foiz).border = thin_border  # Chart uchun raqam
            row += 1
        
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 18
        
        # Bar chart - TTJ davomat (6-ustundagi raqamdan foydalanadi)
        chart_row = row + 2
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = "TTJ Davomat Foizi (Oxirgi 7 kun)"
        chart.y_axis.title = 'Foiz (%)'
        chart.x_axis.title = 'TTJ'
        chart.height = 12
        chart.width = 20
        
        # Foiz raqamlari (6-ustun)
        data = Reference(ws, min_col=6, min_row=data_start_row, max_row=row-1)
        cats = Reference(ws, min_col=1, min_row=data_start_row, max_row=row-1)
        chart.add_data(data, titles_from_data=False)
        chart.set_categories(cats)
        
        # 6-ustunni yashirish (faqat chart uchun)
        ws.column_dimensions['F'].hidden = True
        
        ws.add_chart(chart, f"H{chart_row}")
        
        # Fakultet bo'yicha statistika
        ws = wb.create_sheet(title="Fakultet Statistika")
        
        # Header va sana
        current_row = add_sheet_header(ws, "Fakultetlar Bo'yicha Statistika")
        
        headers = ['Fakultet', 'Jami', 'Ruxsat etilgan', 'Ruxsat etilmagan', '0 ball', '1-3 ball']
        header_row = current_row
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border
        
        row = header_row + 1
        # Fakultet bo'yicha statistika - Talaba modelidagi fakultet CharField bo'yicha guruhlash
        fakultet_stats_raw = Talaba.objects.values('fakultet').annotate(
            talabalar_soni=Count('id'),
            ruxsat_etilgan_soni=Count('id', filter=Q(status='ruxsat_etilgan')),
            ruxsat_etilmagan_soni=Count('id', filter=Q(status='ruxsat_etilmagan')),
            zero_ball_soni=Count('id', filter=Q(ball=0)),
            low_ball_soni=Count('id', filter=Q(ball__lte=3, ball__gt=0)),
        ).order_by('fakultet')
        
        for stat in fakultet_stats_raw:
            fakultet_nom = stat['fakultet'] if stat['fakultet'] else 'Noma\'lum'
            ws.cell(row=row, column=1, value=fakultet_nom).border = thin_border
            ws.cell(row=row, column=2, value=stat['talabalar_soni']).border = thin_border
            ws.cell(row=row, column=3, value=stat['ruxsat_etilgan_soni']).border = thin_border
            ws.cell(row=row, column=4, value=stat['ruxsat_etilmagan_soni']).border = thin_border
            ws.cell(row=row, column=5, value=stat['zero_ball_soni']).border = thin_border
            ws.cell(row=row, column=6, value=stat['low_ball_soni']).border = thin_border
            row += 1
        
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 20
    
    # Barcha talabalar to'liq ma'lumotlari (yangi sheet)
    if export_type == 'all':
        ws = wb.create_sheet(title="Barcha Talabalar")
        
        # Header va sana
        current_row = add_sheet_header(ws, "Barcha Talabalar - To'liq Ma'lumotlar")
        
        # Jadval header
        headers = [
            '#', 'Familiya', 'Ism', 'Otasining ismi', 'Fakultet', 'Kurs', 'Guruh',
            'TTJ', 'Qavat', 'Xona', 'Status', 'Ball', 'Qalqon Tekshiruvlari',
            'Telefon', 'Mas\'ul Tyutor', 'Izoh', 'Yaratilgan', 'Yangilangan'
        ]
        header_row = current_row
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.fill = PatternFill(start_color="667EEA", end_color="764BA2", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border
        
        # Barcha talabalarni olish
        talabalar = Talaba.objects.all().order_by('ttj', 'qavat', 'xona', 'familya', 'ism')
        
        # Data
        for idx, talaba in enumerate(talabalar, start=header_row+1):
            # Qalqon tekshiruvlari sonini hisoblash
            qalqon_tekshiruvlari = TekshiruvTarixi.objects.filter(talaba=talaba).count()
            
            ws.cell(row=idx, column=1, value=idx-header_row).border = thin_border
            ws.cell(row=idx, column=2, value=talaba.familya).border = thin_border
            ws.cell(row=idx, column=3, value=talaba.ism).border = thin_border
            ws.cell(row=idx, column=4, value=talaba.otasining_ismi).border = thin_border
            ws.cell(row=idx, column=5, value=talaba.fakultet).border = thin_border
            ws.cell(row=idx, column=6, value=f"{talaba.kurs}-kurs").border = thin_border
            ws.cell(row=idx, column=7, value=talaba.guruh).border = thin_border
            ws.cell(row=idx, column=8, value=f"TTJ-{talaba.ttj}" if talaba.ttj else '-').border = thin_border
            ws.cell(row=idx, column=9, value=talaba.qavat if talaba.qavat else '-').border = thin_border
            ws.cell(row=idx, column=10, value=talaba.xona if talaba.xona else '-').border = thin_border
            ws.cell(row=idx, column=11, value=talaba.get_status_display()).border = thin_border
            
            # Ball - rang bilan
            ball_cell = ws.cell(row=idx, column=12, value=talaba.ball)
            ball_cell.border = thin_border
            if talaba.ball == 0:
                ball_cell.fill = PatternFill(start_color="DC3545", end_color="DC3545", fill_type="solid")
                ball_cell.font = Font(bold=True, color="FFFFFF")
            elif talaba.ball <= 3:
                ball_cell.fill = PatternFill(start_color="FFC107", end_color="FFC107", fill_type="solid")
            else:
                ball_cell.fill = PatternFill(start_color="28A745", end_color="28A745", fill_type="solid")
                ball_cell.font = Font(bold=True, color="FFFFFF")
            
            ws.cell(row=idx, column=13, value=qalqon_tekshiruvlari).border = thin_border
            ws.cell(row=idx, column=14, value=talaba.telefon or '-').border = thin_border
            ws.cell(row=idx, column=15, value=talaba.masul_tyutor or '-').border = thin_border
            ws.cell(row=idx, column=16, value=talaba.izoh or '-').border = thin_border
            ws.cell(row=idx, column=17, value=talaba.created_at.strftime('%d.%m.%Y %H:%M')).border = thin_border
            ws.cell(row=idx, column=18, value=talaba.updated_at.strftime('%d.%m.%Y %H:%M')).border = thin_border
        
        # Column width
        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 18
        ws.column_dimensions['E'].width = 20
        ws.column_dimensions['F'].width = 10
        ws.column_dimensions['G'].width = 12
        ws.column_dimensions['H'].width = 10
        ws.column_dimensions['I'].width = 8
        ws.column_dimensions['J'].width = 8
        ws.column_dimensions['K'].width = 15
        ws.column_dimensions['L'].width = 8
        ws.column_dimensions['M'].width = 18
        ws.column_dimensions['N'].width = 15
        ws.column_dimensions['O'].width = 20
        ws.column_dimensions['P'].width = 30
        ws.column_dimensions['Q'].width = 18
        ws.column_dimensions['R'].width = 18
        
        # Haftalik statistika (oxirgi 4 hafta)
        for hafta_num in range(1, 5):
            # Hafta boshlanishi va oxiri
            # Hafta 1 = eng yaqin hafta (bugundan 7 kun oldin - bugun)
            # Hafta 2 = 8-14 kun oldin
            # Hafta 3 = 15-21 kun oldin
            # Hafta 4 = 22-28 kun oldin
            end_date = timezone.now() - timedelta(weeks=hafta_num-1, days=0)
            start_date = end_date - timedelta(days=7)
            
            hafta_nomi = f"Hafta {hafta_num} ({start_date.strftime('%d.%m')} - {end_date.strftime('%d.%m.%Y')})"
            ws = wb.create_sheet(title=f"Hafta {hafta_num}")
            
            # Header va sana
            current_row = add_sheet_header(ws, f"Haftalik Statistika - {hafta_nomi}")
            
            # Umumiy statistika
            stats_row = current_row
            ws.cell(row=stats_row, column=1, value="Ko'rsatkich").font = Font(bold=True, size=12)
            ws.cell(row=stats_row, column=2, value="Qiymat").font = Font(bold=True, size=12)
            ws.cell(row=stats_row, column=1).fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
            ws.cell(row=stats_row, column=2).fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
            ws.cell(row=stats_row, column=1).font = Font(bold=True, color="FFFFFF", size=12)
            ws.cell(row=stats_row, column=2).font = Font(bold=True, color="FFFFFF", size=12)
            ws.cell(row=stats_row, column=1).border = thin_border
            ws.cell(row=stats_row, column=2).border = thin_border
            
            # Haftalik ma'lumotlar
            haftalik_tekshiruvlar = TekshiruvTarixi.objects.filter(
                kelgan_vaqt__gte=start_date,
                kelgan_vaqt__lt=end_date
            )
            haftalik_kirishlar = haftalik_tekshiruvlar.filter(status='kirildi').count()
            haftalik_ball_ajratilganlar = haftalik_tekshiruvlar.filter(status='ball_ajratildi').count()
            haftalik_qaytarilganlar = haftalik_tekshiruvlar.filter(status='qaytarildi').count()
            
            # TTJ davomat
            haftalik_davomat = TTJDavomatTarixi.objects.filter(
                sana__gte=start_date.date(),
                sana__lt=end_date.date()
            )
            haftalik_kelganlar = haftalik_davomat.filter(status='kelgan').count()
            haftalik_kelmaganlar = haftalik_davomat.filter(status='kelmagan').count()
            haftalik_kechikkanlar = haftalik_davomat.filter(status='kechikkan').count()
            
            stats_data = [
                ['Jami Qalqon tekshiruvlari', haftalik_tekshiruvlar.count()],
                ['Kirishlar', haftalik_kirishlar],
                ['Ball ajratilganlar', haftalik_ball_ajratilganlar],
                ['Qaytarilganlar', haftalik_qaytarilganlar],
                ['Jami TTJ davomat', haftalik_davomat.count()],
                ['Kelganlar', haftalik_kelganlar],
                ['Kelmaganlar', haftalik_kelmaganlar],
                ['Kechikkanlar', haftalik_kechikkanlar],
            ]
            
            for idx, (label, value) in enumerate(stats_data, start=stats_row+1):
                ws.cell(row=idx, column=1, value=label).border = thin_border
                ws.cell(row=idx, column=2, value=value).border = thin_border
                ws.cell(row=idx, column=1).font = Font(bold=True, size=11)
                ws.cell(row=idx, column=2).font = Font(size=11)
            
            # Talabalar ro'yxati (bu haftada tekshirilganlar)
            talabalar_row = stats_row + len(stats_data) + 3
            ws.cell(row=talabalar_row, column=1, value="Bu haftada tekshirilgan talabalar").font = Font(bold=True, size=12, color="FFFFFF")
            ws.cell(row=talabalar_row, column=1).fill = PatternFill(start_color="667EEA", end_color="764BA2", fill_type="solid")
            ws.merge_cells(f'A{talabalar_row}:H{talabalar_row}')
            
            talabalar_headers = ['#', 'F.I.O', 'Fakultet', 'TTJ', 'Qavat', 'Xona', 'Tekshiruvlar soni', 'Ball']
            talabalar_header_row = talabalar_row + 2
            for col, header in enumerate(talabalar_headers, 1):
                cell = ws.cell(row=talabalar_header_row, column=col, value=header)
                cell.font = Font(bold=True, color="FFFFFF", size=11)
                cell.fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = thin_border
            
            # Bu haftada tekshirilgan talabalar
            haftalik_tekshirilgan_talabalar = Talaba.objects.filter(
                tekshiruvlar__kelgan_vaqt__gte=start_date,
                tekshiruvlar__kelgan_vaqt__lt=end_date
            ).distinct().annotate(
                tekshiruvlar_soni=Count('tekshiruvlar', filter=Q(
                    tekshiruvlar__kelgan_vaqt__gte=start_date,
                    tekshiruvlar__kelgan_vaqt__lt=end_date
                ))
            ).order_by('-tekshiruvlar_soni', 'familya', 'ism')
            
            data_start_row = talabalar_header_row + 1
            for idx, talaba in enumerate(haftalik_tekshirilgan_talabalar, start=data_start_row):
                ws.cell(row=idx, column=1, value=idx-data_start_row+1).border = thin_border
                ws.cell(row=idx, column=2, value=talaba.get_full_name()).border = thin_border
                ws.cell(row=idx, column=3, value=talaba.fakultet).border = thin_border
                ws.cell(row=idx, column=4, value=f"TTJ-{talaba.ttj}" if talaba.ttj else '-').border = thin_border
                ws.cell(row=idx, column=5, value=talaba.qavat if talaba.qavat else '-').border = thin_border
                ws.cell(row=idx, column=6, value=talaba.xona if talaba.xona else '-').border = thin_border
                ws.cell(row=idx, column=7, value=talaba.tekshiruvlar_soni).border = thin_border
                ball_cell = ws.cell(row=idx, column=8, value=talaba.ball)
                ball_cell.border = thin_border
                if talaba.ball == 0:
                    ball_cell.fill = PatternFill(start_color="DC3545", end_color="DC3545", fill_type="solid")
                    ball_cell.font = Font(bold=True, color="FFFFFF")
                elif talaba.ball <= 3:
                    ball_cell.fill = PatternFill(start_color="FFC107", end_color="FFC107", fill_type="solid")
                else:
                    ball_cell.fill = PatternFill(start_color="28A745", end_color="28A745", fill_type="solid")
                    ball_cell.font = Font(bold=True, color="FFFFFF")
            
            # Column width
            ws.column_dimensions['A'].width = 5
            ws.column_dimensions['B'].width = 25
            ws.column_dimensions['C'].width = 20
            ws.column_dimensions['D'].width = 10
            ws.column_dimensions['E'].width = 8
            ws.column_dimensions['F'].width = 8
            ws.column_dimensions['G'].width = 18
            ws.column_dimensions['H'].width = 8
    
    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    filename = f"statistika_{export_type}_{sana_vaqt_short}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    wb.save(response)
    return response