from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from appointments.models import Appointment
from .forms import LoginForm  

# -------------------------
# Главная страница — редирект по роли
# -------------------------
def home_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('admin_dashboard')
        elif request.user.role == 'vet':
            return redirect('vet_dashboard')
    return redirect('login')


# -------------------------
# Кабинет ветеринара
# -------------------------
@login_required
def vet_dashboard(request):
    if request.user.role != 'vet':
        return redirect('admin_dashboard')

    today = timezone.now().date()
    appointments_today = Appointment.objects.filter(
        vet=request.user,
        scheduled_from__date=today,
        status__in=['scheduled', 'checked_in']
    ).order_by('scheduled_from')

    return render(request, 'core/vet_dashboard.html', {
        'appointments': appointments_today,
    })


# -------------------------
# Кабинет администратора
# -------------------------
@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('vet_dashboard')

    appointments = Appointment.objects.all().order_by('-scheduled_from')[:10]

    return render(request, 'core/admin_dashboard.html', {
        'appointments': appointments,
    })


# -------------------------
# Логин
# -------------------------
def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('admin_dashboard')
        elif request.user.role == 'vet':
            return redirect('vet_dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                if user.role == 'admin':
                    return redirect('admin_dashboard')
                else:
                    return redirect('vet_dashboard')
            else:
                messages.error(request, "Неправильный логин или пароль")
    else:
        form = LoginForm()

    return render(request, 'core/login.html', {'form': form})


# -------------------------
# Логаут
# -------------------------
def logout_view(request):
    logout(request)
    return redirect('login')
