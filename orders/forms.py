from django import forms  # модуль форм Django
from .models import Order  # модель заказа


class OrderCreateForm(forms.ModelForm):  # форма оформления заказа на основе встроенной модели Order
    class Meta:
        model = Order  # привязка к модели заказа
        fields = ['first_name', 'last_name', 'phone', 'email', 'address', 'comment']
        widgets = {  # настройка HTML-виджетов полей
            'address': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Город, улица, дом, квартира'}),
            'comment': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Пожелания к доставке или заказу'}),
        }