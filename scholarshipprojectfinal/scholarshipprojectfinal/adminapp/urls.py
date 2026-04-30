from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
path('applications/', views.manage_applications, name='manage_applications'),
]