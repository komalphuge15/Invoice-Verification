from django.contrib import admin
from django.urls import path
from app import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('',views.websiteindex, name='websiteindex'),
    path('system_login',views.system_login, name='system_login'),
    path('dashboard',views.dashboard, name='dashboard'),
    path('add_bank',views.add_bank, name='add_bank'),
    path('bank/edit/<int:pk>', views.edit_bank, name='edit_bank'),
    path('bank/delete/<int:pk>', views.delete_bank, name='delete_bank'),
    path('logout/', views.admin_logout, name='logout'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)