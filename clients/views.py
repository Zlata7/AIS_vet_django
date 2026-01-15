from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from clients.models import Client
from clients.forms import ClientForm
from pets.models import Pet  # Pet из отдельного приложения

@login_required
def client_list(request):
    if not request.user.is_admin:
        return redirect('vet_dashboard')

    clients = Client.objects.all().order_by('full_name')

    # Фильтры через GET-параметры
    search_name = request.GET.get('search_name', '')
    search_phone = request.GET.get('search_phone', '')
    search_email = request.GET.get('search_email', '')
    search_address = request.GET.get('search_address', '')
    search_status = request.GET.get('search_status', 'active')  # active, archived, all
    search_pet_name = request.GET.get('search_pet_name', '')
    search_pet_species = request.GET.get('search_pet_species', '')

    if search_name:
        clients = clients.filter(full_name__icontains=search_name)
    if search_phone:
        clients = clients.filter(phone__icontains=search_phone)
    if search_email:
        clients = clients.filter(email__icontains=search_email)
    if search_address:
        clients = clients.filter(address__icontains=search_address)
    if search_status == 'active':
        clients = clients.filter(is_deleted=False)
    elif search_status == 'archived':
        clients = clients.filter(is_deleted=True)
    # else all — ничего не фильтруем по is_deleted

    # фильтруем по питомцам
    if search_pet_name or search_pet_species:
        clients = clients.filter(
            pets__name__icontains=search_pet_name,
            pets__species__icontains=search_pet_species
        ).distinct()

    return render(request, 'clients/client_list.html', {
        'clients': clients,
        'search_name': search_name,
        'search_phone': search_phone,
        'search_email': search_email,
        'search_address': search_address,
        'search_status': search_status,
        'search_pet_name': search_pet_name,
        'search_pet_species': search_pet_species
    })


@login_required
def client_detail(request, pk):
    if not request.user.is_admin:
        return redirect('vet_dashboard')

    client = get_object_or_404(Client, pk=pk)
    pets = Pet.objects.filter(owner=client, is_deleted=False)
    return render(request, 'clients/client_detail.html', {
        'client': client,
        'pets': pets
    })


@login_required
def client_create_modal(request):
    """
    Модальное окно для создания клиента. Возвращает JSON при успешном создании.
    """
    if not request.user.is_admin:
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)

    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            return JsonResponse({
                'success': True,
                'client': {
                    'id': client.id,
                    'full_name': client.full_name,
                    'phone': client.phone,
                    'email': client.email,
                    'address': client.address
                }
            })
        else:
            # возвращаем HTML формы с ошибками
            return render(request, 'clients/client_form_modal.html', {'form': form})
    else:
        form = ClientForm()
        return render(request, 'clients/client_form_modal.html', {'form': form})


@login_required
def client_edit_modal(request, pk):
    """
    Модальное окно для редактирования клиента.
    """
    if not request.user.is_admin:
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)

    client = get_object_or_404(Client, pk=pk)

    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            client = form.save()
            return JsonResponse({
                'success': True,
                'client': {
                    'id': client.id,
                    'full_name': client.full_name,
                    'phone': client.phone,
                    'email': client.email,
                    'address': client.address
                }
            })
        else:
            return render(request, 'clients/client_form_modal.html', {'form': form, 'client': client})
    else:
        form = ClientForm(instance=client)
        return render(request, 'clients/client_form_modal.html', {'form': form, 'client': client})


@login_required
def client_archive(request):
    """
    Массовое архивирование: передаются selected_ids через POST.
    """
    if not request.user.is_admin:
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)

    if request.method == 'POST':
        ids = request.POST.getlist('selected_ids[]')  # массив выделенных клиентов
        Client.objects.filter(id__in=ids).update(is_deleted=True)
        return JsonResponse({'success': True})

    return JsonResponse({'error': 'Неверный метод'}, status=400)
