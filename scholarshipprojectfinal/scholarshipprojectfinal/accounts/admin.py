from django.contrib import admin

from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('fullname', 'username', 'email', 'role')
    list_filter = ('role',)
    search_fields = ('fullname', 'username', 'email')
