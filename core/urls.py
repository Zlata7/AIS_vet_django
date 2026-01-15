from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('vet/', views.vet_dashboard, name='vet_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
