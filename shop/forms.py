from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

from .models import Order

phone_validator = RegexValidator(r"^\+998\d{9}$", "Telefon raqami +998901234567 ko‘rinishida bo‘lishi kerak.")


class OrderForm(forms.ModelForm):
    phone = forms.CharField(label="Telefon", max_length=13, validators=[phone_validator])

    class Meta:
        model = Order
        fields = ["customer_name", "phone", "address", "payment"]

    def clean_phone(self):
        return self.cleaned_data["phone"].replace(" ", "")

    def clean_customer_name(self):
        v = self.cleaned_data["customer_name"].strip()
        if len(v) < 3:
            raise forms.ValidationError("Ismni to‘liq kiriting.")
        return v

    def clean_address(self):
        v = self.cleaned_data["address"].strip()
        if len(v) < 5:
            raise forms.ValidationError("Manzilni to‘liq kiriting.")
        return v


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Ism-familiya", max_length=150)

    class Meta:
        model = User
        fields = ["username", "first_name"]
