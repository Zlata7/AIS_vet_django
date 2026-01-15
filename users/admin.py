from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        'username', 'full_name', 'role', 'email', 'phone',
        'is_active', 'is_staff', 'is_deleted', 'created_at'
    )
    list_filter = ('role', 'is_active', 'is_deleted', 'is_staff')
    search_fields = ('username', 'full_name', 'email')
    ordering = ('full_name', 'username')

    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Личные данные'), {'fields': ('full_name', 'email', 'phone')}),
        (_('Роль и статус'), {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'is_deleted')
        }),
        (_('Даты'), {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')
        }),
        (_('Права'), {'fields': ('groups', 'user_permissions')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'password1', 'password2',
                'full_name', 'email', 'phone',
                'role', 'is_staff', 'is_active'
            ),
        }),
    )
