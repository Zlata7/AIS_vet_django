# visits/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from appointments.models import Appointment
from .models import Visit
from .forms import VisitForm, MedicalCardEntryForm


def _is_admin(user):
    return getattr(user, "is_admin", False) or user.is_superuser


@login_required
def create_from_appointment(request, appointment_id: int):
    appt = get_object_or_404(Appointment, pk=appointment_id)

    # ветврач видит только свои записи
    if not _is_admin(request.user) and getattr(request.user, "is_vet", False) and appt.vet != request.user:
        return redirect("appointments:list")

    # если визит уже есть — открываем
    if hasattr(appt, "visit") and appt.visit:
        return redirect("visits:detail", pk=appt.visit.pk)

    # создаём визит (pet/vet/visit_date подтянутся через save())
    visit = Visit.objects.create(
        appointment=appt,
        pet=appt.pet,
        vet=appt.vet,
        visit_date=appt.scheduled_from
    )
    return redirect("visits:detail", pk=visit.pk)


@login_required
def visit_detail(request, pk: int):
    visit = get_object_or_404(Visit, pk=pk)
    appt = visit.appointment

    # ветврач видит только свои визиты
    if not _is_admin(request.user) and getattr(request.user, "is_vet", False) and appt.vet != request.user:
        return redirect("appointments:list")

    # --- формы ---
    if request.method == "POST":
        # различаем, какая форма отправлена
        if "save_visit" in request.POST:
            visit_form = VisitForm(request.POST, instance=visit)
            entry_form = MedicalCardEntryForm()
            if visit_form.is_valid():
                visit_form.save()
                return redirect("visits:detail", pk=visit.pk)

        elif "add_entry" in request.POST:
            visit_form = VisitForm(instance=visit)
            entry_form = MedicalCardEntryForm(request.POST)
            if entry_form.is_valid():
                # через твой метод add_entry (он сам создаст MedicalCardEntry)
                visit.add_entry(
                    entry_type=entry_form.cleaned_data["entry_type"],
                    text=entry_form.cleaned_data["entry_text"],
                )
                return redirect("visits:detail", pk=visit.pk)
        else:
            visit_form = VisitForm(instance=visit)
            entry_form = MedicalCardEntryForm()
    else:
        visit_form = VisitForm(instance=visit)
        entry_form = MedicalCardEntryForm()

    entries = visit.get_entries()

    return render(
        request,
        "visits/visit_detail.html",
        {
            "visit": visit,
            "appointment": appt,
            "visit_form": visit_form,
            "entry_form": entry_form,
            "entries": entries,
        },
    )


@login_required
def start_visit(request, pk: int):
    visit = get_object_or_404(Visit, pk=pk)
    if request.method == "POST":
        visit.start_visit()
        return redirect("visits:detail", pk=visit.pk)
    return render(request, "visits/visit_confirm.html", {"visit": visit, "action": "start"})


@login_required
def close_visit(request, pk: int):
    visit = get_object_or_404(Visit, pk=pk)
    if request.method == "POST":
        visit.close_visit()
        return redirect("visits:detail", pk=visit.pk)
    return render(request, "visits/visit_confirm.html", {"visit": visit, "action": "close"})
