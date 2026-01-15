from pets.models import Pet
from pets.forms import PetForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect


@login_required
def pet_list(request):
    if not request.user.is_admin:
        return redirect('vet_dashboard')

    pets = Pet.objects.filter(is_deleted=False).select_related('client').order_by('name')

    # Пример фильтрации
    search_name = request.GET.get('name', '')
    owner_id = request.GET.get('owner', '')
    species = request.GET.get('species', '')

    if search_name:
        pets = pets.filter(name__icontains=search_name)
    if owner_id:
        pets = pets.filter(client__id=owner_id)
    if species:
        pets = pets.filter(species__icontains=species)

    return render(request, 'pets/pet_list.html', {
        'pets': pets,
        'search_name': search_name,
        'owner_id': owner_id,
        'species': species,
    })


@login_required
def pet_detail(request, pk):
    if not request.user.is_admin:
        return redirect('vet_dashboard')

    pet = get_object_or_404(Pet, pk=pk)
    return render(request, 'pets/pet_detail.html', {'pet': pet})


@login_required
def pet_create(request):
    if not request.user.is_admin:
        return redirect('vet_dashboard')

    if request.method == 'POST':
        form = PetForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('pet_list')
    else:
        form = PetForm()
    return render(request, 'pets/pet_form.html', {'form': form})


@login_required
def pet_edit(request, pk):
    if not request.user.is_admin:
        return redirect('vet_dashboard')

    pet = get_object_or_404(Pet, pk=pk)
    if request.method == 'POST':
        form = PetForm(request.POST, instance=pet)
        if form.is_valid():
            form.save()
            return redirect('pet_detail', pk=pet.pk)
    else:
        form = PetForm(instance=pet)
    return render(request, 'pets/pet_form.html', {'form': form})


@login_required
def pet_delete(request, pk):
    if not request.user.is_admin:
        return redirect('vet_dashboard')

    pet = get_object_or_404(Pet, pk=pk)
    pet.is_deleted = True
    pet.save()
    return redirect('pet_list')
