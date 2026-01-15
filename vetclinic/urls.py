from django.contrib import admin
from django.urls import path, include
from clients import views as client_views
from pets import views as pet_views



urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    
    # Клиенты
     path('clients/', client_views.client_list, name='client_list'),
    path('clients/new/', client_views.client_create_modal, name='client_create_modal'),  # модальное окно
    path('clients/<int:pk>/edit/', client_views.client_edit_modal, name='client_edit_modal'),  # редактирование через модальное окно
    path('clients/<int:pk>/', client_views.client_detail, name='client_detail'),
    path('clients/archive/', client_views.client_archive, name='client_archive'),

    # Питомцы
    path('pets/', pet_views.pet_list, name='pet_list'),
    path('pets/new/', pet_views.pet_create, name='pet_create'),
    path('pets/<int:pk>/', pet_views.pet_detail, name='pet_detail'),
    path('pets/<int:pk>/edit/', pet_views.pet_edit, name='pet_edit'),
    path('pets/<int:pk>/delete/', pet_views.pet_delete, name='pet_delete'),

    path("appointments/", include("appointments.urls")),
    path("visits/", include("visits.urls")),
    path("medical-cards/", include("medical_cards.urls")),
]
