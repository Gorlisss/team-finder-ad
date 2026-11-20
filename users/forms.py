import re

from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.password_validation import validate_password

from team_finder.validators import validate_github_url

from .models import User

PHONE_RE = re.compile(r"^(\+7|8)\d{10}$")


class RegisterForm(forms.ModelForm):
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ("name", "surname", "email", "password")

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)  # валидаторы из AUTH_PASSWORD_VALIDATORS
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(label="Email")
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.user = None

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")
        if email and password:
            self.user = authenticate(self.request, username=email,
                                     password=password)
            if self.user is None:
                raise forms.ValidationError("Неверный email или пароль")
        return cleaned_data


class EditProfileForm(forms.ModelForm):
    avatar = forms.ImageField(
        label="Аватар", required=False,
        widget=forms.FileInput(attrs={"accept": "image/*"})
    )

    class Meta:
        model = User
        fields = ("name", "surname", "avatar", "about", "phone", "github_url")
        widgets = {"about": forms.Textarea(
            attrs={"rows": 4, "maxlength": 256}
            )
        }

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        if not phone:
            return None
        if not PHONE_RE.match(phone):
            raise forms.ValidationError(
                "Телефон должен быть в формате 8XXXXXXXXXX или +7XXXXXXXXXX."
            )
        phone = "+7" + phone[-10:]
        duplicates = User.objects.filter(phone=phone).exclude(
            pk=self.instance.pk
        )
        if duplicates.exists():
            raise forms.ValidationError(
                "Пользователь с таким номером уже существует."
            )
        return phone

    def clean_github_url(self):
        github_url = self.cleaned_data.get("github_url", "")
        validate_github_url(github_url)
        return github_url


class ChangePasswordForm(PasswordChangeForm):
    """Поля: old_password, new_password1, new_password2."""
