from django import forms
from .models import User
from django.contrib.auth.forms import UserCreationForm, UserChangeForm

class UserForm(UserCreationForm):  # можно использовать UserChangeForm для редактирования
    class Meta:
        model = User
        fields = ['username', 'full_name', 'email', 'phone', 'role', 'is_active']
