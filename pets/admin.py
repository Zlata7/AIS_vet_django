from django.contrib import admin
from .models import Pet


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('name', 'species', 'breed', 'gender', 'client', 'chip_number', 'approximate_age', 'is_deleted')
    list_filter = ('species', 'gender', 'is_deleted')
    search_fields = ('name', 'chip_number', 'client__full_name', 'breed')
    ordering = ('name',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20
