from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('scholarships/', views.scholarships, name='scholarships'),
    path('applications/', views.applications, name='applications'),
    path('notifications/', views.notifications, name='notifications'),
]