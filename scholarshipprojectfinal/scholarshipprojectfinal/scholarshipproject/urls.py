from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('adminapp/', include('adminapp.urls')),
    path('studentapp/', include('studentapp.urls')),
    path('accounts/', include('accounts.urls')),
]
