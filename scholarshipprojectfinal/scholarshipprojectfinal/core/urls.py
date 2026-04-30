from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('status/', views.status, name='status'),
    path('dashboard/', views.dashboard, name='dashboard'),

]