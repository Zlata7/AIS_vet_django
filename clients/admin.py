from django.contrib import admin
from .models import Client


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'email', 'created_at', 'is_deleted')
    list_filter = ('is_deleted',)
    search_fields = ('full_name', 'phone', 'email')
    ordering = ('full_name',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20
