from django.contrib import admin
from .models import MedicalCardEntry


@admin.register(MedicalCardEntry)
class MedicalCardEntryAdmin(admin.ModelAdmin):
    list_display = ('visit', 'get_entry_type_display', 'entry_date', 'author', 'is_deleted')
    list_filter = ('entry_type', 'is_deleted', 'visit__pet__species')
    search_fields = ('entry_text', 'author__full_name', 'visit__pet__name')
    date_hierarchy = 'entry_date'
    ordering = ('-entry_date',)
    readonly_fields = ('entry_date',)
    list_per_page = 30