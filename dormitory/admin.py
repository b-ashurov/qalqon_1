from django.contrib import admin
from django.utils.html import format_html
from .models import Fakultet, TTJ, QalqonGuruhi, Talaba, TekshiruvTarixi, StatistikaUser, TTJDavomatTarixi


# ==================== CUSTOM ADMIN SITE ====================
class CustomAdminSite(admin.AdminSite):
    site_header = format_html('<span style="color: white; font-size: 24px;">🏢 Yotoqxona Boshqaruv Tizimi</span>')
    site_title = "Yotoqxona Admin"
    index_title = format_html('<span style="font-size: 20px;">Admin Panel</span>')

    def each_context(self, request):
        context = super().each_context(request)
        context['custom_style'] = True
        return context
    
    def get_app_list(self, request):
        """Admin panel app listini customize qilish"""
        app_list = super().get_app_list(request)
        for app in app_list:
            for model in app['models']:
                # Talaba qo'shish (TTJ kesimida) model uchun nomni to'g'rilash
                if model['object_name'] == 'Fakultet':
                    model['name'] = 'Talaba qo\'shish (TTJ kesimida)'
                    model['name_plural'] = 'Talaba qo\'shish (TTJ kesimida)'
                # TTJ_davomat model uchun nomni to'g'rilash
                elif model['object_name'] == 'TTJ':
                    model['name'] = 'TTJ_davomat'
                    model['name_plural'] = 'TTJ_davomat'
        return app_list


# Custom admin site yaratish
admin_site = CustomAdminSite(name='custom_admin')

# Default admin site o'rniga custom admin site'ni ishlatish
admin.site = admin_site


# ==================== TALABA QO'SHISH (TTJ KESIMIDA) ADMIN ====================
# Bu bo'limda TTJlar ro'yxati yaratiladi (Talaba qo'shish uchun)
@admin.register(Fakultet, site=admin_site)
class FakultetAdmin(admin.ModelAdmin):
    verbose_name = 'Talaba qo\'shish (TTJ kesimida)'
    verbose_name_plural = 'Talaba qo\'shish (TTJ kesimida)'
    
    list_display = ['nom_display', 'login_display', 'password_display', 'created_display']
    list_filter = ['created_at']
    search_fields = ['nom', 'login']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Ma\'lumotlar', {
            'fields': ('nom', 'login', 'password')
        }),
        ('Vaqt', {
            'fields': ('created_at',)
        }),
    )
    
    def nom_display(self, obj):
        return format_html(
            '<span style="font-weight: 600; color: #667eea;">🏛️ {}</span>',
            obj.nom
        )
    nom_display.short_description = 'TTJlar ro\'yxati'
    
    def login_display(self, obj):
        return format_html(
            '<code style="background: #f0f0f0; padding: 5px 10px; border-radius: 5px;">{}</code>',
            obj.login
        )
    login_display.short_description = 'Login'
    
    def password_display(self, obj):
        return format_html(
            '<code style="background: #fff3cd; padding: 5px 10px; border-radius: 5px; color: #856404;">{}</code>',
            obj.password
        )
    password_display.short_description = 'Parol'
    
    def created_display(self, obj):
        return format_html('<span style="color: #6c757d;">📅 {}</span>', obj.created_at.strftime('%d.%m.%Y'))
    created_display.short_description = 'Yaratilgan'


# ==================== TTJ DAVOMAT ADMIN (TTJ etajkomlari uchun login/parol) ====================
# Har bir TTJ etajkomlari uchun login/parol berish uchun
# Bu bo'limda TTJ yaratiladi va ular bu login/parol bilan tizimga kirib davomat olishadi
@admin.register(TTJ, site=admin_site)
class TTJDavomatAdmin(admin.ModelAdmin):
    verbose_name = 'TTJ_davomat'
    verbose_name_plural = 'TTJ_davomat'
    
    list_display = ['full_name_display', 'bino_display', 'login_display', 'password_display', 'created_display']
    list_filter = ['bino_raqami', 'created_at']
    search_fields = ['ism', 'familya', 'login', 'bino_raqami']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Shaxsiy ma\'lumotlar', {
            'fields': ('ism', 'familya', 'bino_raqami')
        }),
        ('Kirish ma\'lumotlari (Davomat olish uchun)', {
            'fields': ('login', 'password'),
            'description': 'Har bir TTJ etajkomlari uchun login va parol yarating. Ular bu login/parol bilan tizimga kirib davomat olishadi.'
        }),
        ('Vaqt', {
            'fields': ('created_at',)
        }),
    )
    
    def formfield_for_choice_field(self, db_field, request, **kwargs):
        """Bino raqami dropdown'ida faqat mavjud TTJ'lar ko'rsatilishi uchun"""
        if db_field.name == 'bino_raqami':
            # "Talaba qo'shish (TTJ kesimida)" bo'limida mavjud bo'lgan TTJ raqamlarini olish
            mavjud_ttj_raqamlari = set()
            
            # Fakultet modelidan TTJ raqamlarini olish
            fakultet_ttjlar = Fakultet.objects.filter(nom__icontains='TTJ').order_by('nom')
            for fakultet in fakultet_ttjlar:
                try:
                    nom_upper = fakultet.nom.upper().strip()
                    if 'TTJ-' in nom_upper:
                        ttj_str = nom_upper.replace('TTJ-', '').strip()
                        ttj_raqami = int(ttj_str)
                        mavjud_ttj_raqamlari.add(ttj_raqami)
                    elif '-TTJ' in nom_upper:
                        ttj_str = nom_upper.replace('-TTJ', '').strip()
                        ttj_raqami = int(ttj_str)
                        mavjud_ttj_raqamlari.add(ttj_raqami)
                except (ValueError, AttributeError):
                    continue
            
            # Mavjud TTJ yozuvlaridagi bino raqamlarini ham qo'shish (tahrirlash uchun)
            mavjud_ttj_yozuvlari = TTJ.objects.values_list('bino_raqami', flat=True).distinct()
            mavjud_ttj_raqamlari.update(mavjud_ttj_yozuvlari)
            
            # Faqat mavjud TTJ raqamlari uchun choices yaratish
            if mavjud_ttj_raqamlari:
                kwargs['choices'] = [(i, f'TTJ-{i}') for i in sorted(mavjud_ttj_raqamlari)]
            else:
                # Agar hech qanday TTJ bo'lmasa, bo'sh choices
                kwargs['choices'] = []
        
        return super().formfield_for_choice_field(db_field, request, **kwargs)
    
    def changelist_view(self, request, extra_context=None):
        """Add button textini o'zgartirish uchun"""
        extra_context = extra_context or {}
        extra_context['add_button_text'] = 'Komendant qo\'shish'
        return super().changelist_view(request, extra_context)
    
    def full_name_display(self, obj):
        return format_html(
            '<span style="font-weight: 600; color: #f093fb;">👤 {} {}</span>',
            obj.familya, obj.ism
        )
    full_name_display.short_description = 'Komendant F.I.O'
    
    def bino_display(self, obj):
        return format_html(
            '<span style="background: #f093fb; color: white; padding: 5px 10px; border-radius: 5px; font-weight: 600;">TTJ-{}</span>',
            obj.bino_raqami
        )
    bino_display.short_description = 'Bino'
    
    def login_display(self, obj):
        return format_html(
            '<code style="background: #f0f0f0; padding: 5px 10px; border-radius: 5px;">{}</code>',
            obj.login
        )
    login_display.short_description = 'Login'
    
    def password_display(self, obj):
        return format_html(
            '<code style="background: #fff3cd; padding: 5px 10px; border-radius: 5px; color: #856404;">{}</code>',
            obj.password
        )
    password_display.short_description = 'Parol'
    
    def created_display(self, obj):
        return format_html('<span style="color: #6c757d;">📅 {}</span>', obj.created_at.strftime('%d.%m.%Y'))
    created_display.short_description = 'Yaratilgan'


# ==================== QALQON GURUHI ADMIN (Qalqon tekshiruv uchun) ====================
@admin.register(QalqonGuruhi, site=admin_site)
class QalqonGuruhiAdmin(admin.ModelAdmin):
    list_display = ['nom_display', 'login_display', 'password_display', 'created_display']
    list_filter = ['created_at']
    search_fields = ['nom', 'login']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Ma\'lumotlar', {
            'fields': ('nom', 'login', 'password')
        }),
        ('Vaqt', {
            'fields': ('created_at',)
        }),
    )
    
    def nom_display(self, obj):
        return format_html(
            '<span style="font-weight: 600; color: #43e97b;">🛡️ {}</span>',
            obj.nom
        )
    nom_display.short_description = 'Guruh nomi'
    
    def login_display(self, obj):
        return format_html(
            '<code style="background: #f0f0f0; padding: 5px 10px; border-radius: 5px;">{}</code>',
            obj.login
        )
    login_display.short_description = 'Login'
    
    def password_display(self, obj):
        return format_html(
            '<code style="background: #fff3cd; padding: 5px 10px; border-radius: 5px; color: #856404;">{}</code>',
            obj.password
        )
    password_display.short_description = 'Parol'
    
    def created_display(self, obj):
        return format_html('<span style="color: #6c757d;">📅 {}</span>', obj.created_at.strftime('%d.%m.%Y'))
    created_display.short_description = 'Yaratilgan'


# ==================== STATISTIKA USER ADMIN ====================
@admin.register(StatistikaUser, site=admin_site)
class StatistikaUserAdmin(admin.ModelAdmin):
    list_display = ['full_name_display', 'login_display', 'password_display', 'faol_display', 'created_display']
    list_filter = ['faol', 'created_at']
    search_fields = ['ism', 'familya', 'login']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Shaxsiy ma\'lumotlar', {
            'fields': ('ism', 'familya')
        }),
        ('Kirish ma\'lumotlari', {
            'fields': ('login', 'password', 'faol')
        }),
        ('Vaqt', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def full_name_display(self, obj):
        return format_html(
            '<span style="font-weight: 600; color: #667eea;">📊 {} {}</span>',
            obj.familya, obj.ism
        )
    full_name_display.short_description = 'F.I.O'
    
    def login_display(self, obj):
        return format_html(
            '<code style="background: #f0f0f0; padding: 5px 10px; border-radius: 5px;">{}</code>',
            obj.login
        )
    login_display.short_description = 'Login'
    
    def password_display(self, obj):
        return format_html(
            '<code style="background: #fff3cd; padding: 5px 10px; border-radius: 5px; color: #856404;">{}</code>',
            obj.password
        )
    password_display.short_description = 'Parol'
    
    def faol_display(self, obj):
        if obj.faol:
            return format_html('<span style="color: #28a745; font-weight: 600;">✅ Faol</span>')
        return format_html('<span style="color: #dc3545; font-weight: 600;">❌ Nofaol</span>')
    faol_display.short_description = 'Holat'
    
    def created_display(self, obj):
        return format_html('<span style="color: #6c757d;">📅 {}</span>', obj.created_at.strftime('%d.%m.%Y'))
    created_display.short_description = 'Yaratilgan'

# TTJDavomatTarixi - faqat tarix, admin panelda ko'rsatilmaydi (faqat davomat olinadi)
