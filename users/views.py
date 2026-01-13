from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User
from .forms import UserForm 




# -------------------------
# Перенаправление после логина
# -------------------------
def login_redirect(request):
    if request.user.is_authenticated:
        if request.user.is_admin:
            return redirect('admin_dashboard')
        elif request.user.is_vet:
            return redirect('vet_dashboard')
    return redirect('login')


# -------------------------
# Дашборд ветеринара
# -------------------------
@login_required
def vet_dashboard(request):
    if not request.user.is_vet:
        return redirect('home')
    # Здесь можно добавить логику для отображения приёмов ветеринара
    return render(request, 'vet_dashboard.html')


# -------------------------
# Дашборд администратора
# -------------------------
@login_required
def admin_dashboard(request):
    if not request.user.is_admin:
        return redirect('home')
    return render(request, 'admin_dashboard.html')


# -------------------------
# Список пользователей (только для админа)
# -------------------------
@login_required
def user_list(request):
    if not request.user.is_admin:
        return redirect('home')
    users = User.objects.filter(is_deleted=False).order_by('full_name')
    return render(request, 'users/user_list.html', {'users': users})


# -------------------------
# Создание нового пользователя
# -------------------------
@login_required
def user_create(request):
    if not request.user.is_admin:
        return redirect('home')

    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Пользователь успешно создан")
            return redirect('user_list')
    else:
        form = UserForm()

    return render(request, 'users/user_form.html', {'form': form, 'title': 'Создать пользователя'})


# -------------------------
# Редактирование существующего пользователя
# -------------------------
@login_required
def user_edit(request, pk):
    if not request.user.is_admin:
        return redirect('home')

    user = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Пользователь успешно обновлён")
            return redirect('user_list')
    else:
        form = UserForm(instance=user)

    return render(request, 'users/user_form.html', {'form': form, 'title': 'Редактировать пользователя'})


# -------------------------
# Логическое удаление пользователя
# -------------------------
@login_required
def user_soft_delete(request, pk):
    if not request.user.is_admin:
        return redirect('home')

    user = get_object_or_404(User, pk=pk)
    if user.pk == request.user.pk:
        messages.error(request, "Вы не можете удалить самого себя")
        return redirect('user_list')

    user.soft_delete()
    messages.success(request, "Пользователь успешно удалён")
    return redirect('user_list')
