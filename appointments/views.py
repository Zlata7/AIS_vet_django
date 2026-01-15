# appointments/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.utils import timezone

from .models import Appointment
from .forms import AppointmentForm


def _is_admin(user):
    return getattr(user, "is_admin", False) or user.is_superuser


@login_required
def appointment_list(request):
    qs = Appointment.objects.all().select_related("pet", "vet")

    # фильтры
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    vet_id = request.GET.get("vet", "").strip()
    date_from = request.GET.get("from", "").strip()
    date_to = request.GET.get("to", "").strip()

    if q:
        # ищем по кличке питомца / владельцу / телефону (что найдём через связки)
        qs = qs.filter(
            Q(pet__name__icontains=q)
            | Q(pet__client__full_name__icontains=q)
            | Q(pet__client__phone__icontains=q)
        )

    if status:
        qs = qs.filter(status=status)

    if vet_id:
        qs = qs.filter(vet_id=vet_id)

    if date_from:
        qs = qs.filter(scheduled_from__date__gte=date_from)

    if date_to:
        qs = qs.filter(scheduled_from__date__lte=date_to)

    # Если пользователь вет — показываем только его записи
    if not _is_admin(request.user) and getattr(request.user, "is_vet", False):
        qs = qs.filter(vet=request.user)

    qs = qs.order_by("scheduled_from")

    return render(request, "appointments/appointment_list.html", {"appointments": qs})


@login_required
def appointment_create(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("appointments:list")
    else:
        form = AppointmentForm()

    return render(request, "appointments/appointment_form.html", {"form": form, "title": "Новая запись"})


@login_required
def appointment_edit(request, pk: int):
    appt = get_object_or_404(Appointment, pk=pk)

    # вет может редактировать только свои
    if not _is_admin(request.user) and getattr(request.user, "is_vet", False) and appt.vet != request.user:
        return redirect("appointments:list")

    if request.method == "POST":
        form = AppointmentForm(request.POST, instance=appt)
        if form.is_valid():
            form.save()
            return redirect("appointments:list")
    else:
        form = AppointmentForm(instance=appt)

    return render(request, "appointments/appointment_form.html", {"form": form, "title": "Редактировать запись"})


@login_required
def appointment_cancel(request, pk: int):
    appt = get_object_or_404(Appointment, pk=pk)

    if request.method == "POST":
        # мягкая отмена через статус
        if hasattr(appt, "status"):
            appt.status = "cancelled"
            appt.save(update_fields=["status"])
        return redirect("appointments:list")

    return render(request, "appointments/appointment_confirm.html", {"appointment": appt, "action": "cancel"})


@login_required
def appointment_delete(request, pk: int):
    appt = get_object_or_404(Appointment, pk=pk)

    if request.method == "POST":
        appt.delete()
        return redirect("appointments:list")

    return render(request, "appointments/appointment_confirm.html", {"appointment": appt, "action": "delete"})
