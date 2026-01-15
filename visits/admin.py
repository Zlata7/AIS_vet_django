from django.contrib import admin
from .models import Visit


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ('pet', 'vet', 'visit_date', 'next_visit_date')
    list_filter = ('vet',)
    search_fields = ('pet__name', 'complaint', 'diagnosis')
    date_hierarchy = 'visit_date'
    ordering = ('-visit_date',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20