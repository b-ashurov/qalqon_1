from django.urls import path
from . import views

app_name = 'dormitory'

urlpatterns = [
    # Asosiy sahifa - Universal login
    path('', views.universal_login, name='login'),
    path('logout/', views.universal_logout, name='logout'),
    
    # Dashboard sahifalari
    path('fakultet/', views.fakultet_dashboard, name='fakultet_dashboard'),
    path('ttj/', views.ttj_dashboard, name='ttj_dashboard'),
    path('ttj/davomat-panel/', views.ttj_davomat_panel, name='ttj_davomat_panel'),
    path('ttj/davomat-tarix/', views.ttj_davomat_tarix, name='ttj_davomat_tarix'),
    path('ttj/davomat/', views.ttj_davomat_saqlash, name='ttj_davomat_saqlash'),
    path('ttj/face-recognition/', views.ttj_face_recognition, name='ttj_face_recognition'),
    path('ttj/talaba-qidirish/', views.ttj_talaba_qidirish, name='ttj_talaba_qidirish'),
    path('ttj/talaba/add/', views.ttj_talaba_add, name='ttj_talaba_add'),
    path('qalqon/', views.qalqon_dashboard, name='qalqon_dashboard'),
    
    # Talaba CRUD operatsiyalari
    path('fakultet/talaba/add/', views.talaba_add, name='talaba_add'),
    path('fakultet/talaba/<int:talaba_id>/edit/', views.talaba_edit, name='talaba_edit'),
    path('fakultet/talaba/<int:talaba_id>/delete/', views.talaba_delete, name='talaba_delete'),
    
    # Qalqon tekshiruv paneli
    path('qalqon/tekshiruv/', views.qalqon_tekshiruv, name='qalqon_tekshiruv'),
    path('qalqon/tekshiruv/talaba/<int:talaba_id>/', views.qalqon_talaba_tekshiruv, name='qalqon_talaba_tekshiruv'),
    path('qalqon/tekshiruv/talaba/<int:talaba_id>/natija/', views.qalqon_talaba_natija, name='qalqon_talaba_natija'),
    path('qalqon/talaba-qidirish/', views.qalqon_talaba_qidirish, name='qalqon_talaba_qidirish'),
    path('qalqon/face-recognition/', views.qalqon_face_recognition, name='qalqon_face_recognition'),
    path('qalqon/tarix/', views.qalqon_tarix, name='qalqon_tarix'),
    
    # Statistika paneli
    path('statistika/login/', views.statistika_login, name='statistika_login'),
    path('statistika/logout/', views.statistika_logout, name='statistika_logout'),
    path('statistika/', views.statistika_panel, name='statistika_panel'),
    path('statistika/excel-export/<str:export_type>/', views.statistika_excel_export, name='statistika_excel_export'),
    path('statistika/ttj-jonli-holati/', views.ttj_jonli_holati, name='ttj_jonli_holati'),
    
    # Ball reset
    path('fakultet/talaba/<int:talaba_id>/ball-reset/', views.talaba_ball_reset, name='talaba_ball_reset'),
]