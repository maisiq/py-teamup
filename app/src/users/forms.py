from django import forms
from django.contrib.auth.forms import AuthenticationForm as DjangoAuthForm
from django.contrib.auth.forms import BaseUserCreationForm

from .models import User


class CreateUserForm(BaseUserCreationForm):
    telegram_id = forms.CharField(
        label="Telegram ID",
        max_length=128,
        help_text="for notifications in telegram bot",
        strip=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'example: 12381391818',
        }),
        required=False,
    )

    class Meta:
        model = User
        fields = ["email", "telegram_id", "first_name", "last_name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        print(self.fields)
        for field in self.fields.values():
            print(field)
            field.widget.attrs.update({'class': 'form-control'})


class AuthenticationForm(DjangoAuthForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        print(self.fields)
        for field in self.fields.values():
            print(field)
            field.widget.attrs.update({'class': 'form-control'})
