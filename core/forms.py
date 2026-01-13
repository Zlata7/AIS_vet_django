from django import forms
from django.contrib.auth import authenticate

class LoginForm(forms.Form):
    username = forms.CharField(label="Логин", max_length=150, widget=forms.TextInput(attrs={'class': 'input input-bordered w-full'}))
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput(attrs={'class': 'input input-bordered w-full'}))

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get("username")
        password = cleaned_data.get("password")
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise forms.ValidationError("Неверный логин или пароль")
            cleaned_data['user'] = user
        return cleaned_data
