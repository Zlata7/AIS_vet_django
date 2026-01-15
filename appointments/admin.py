from django.contrib import admin
from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('pet', 'vet', 'scheduled_from', 'status', 'created_at')
    list_filter = ('status', 'vet', 'pet__species')
    search_fields = ('pet__name', 'vet__full_name', 'reason')
    date_hierarchy = 'scheduled_from'
    ordering = ('-scheduled_from',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20


@admin.action(description="Создать визит из выбранных записей")
def create_visit(modeladmin, request, queryset):
    for appointment in queryset.filter(status="checked_in"):
        Visit.objects.get_or_create(
            appointment=appointment,
            defaults={
                'pet': appointment.pet,
                'vet': appointment.vet,
                'visit_date': appointment.scheduled_from,
            }
        )