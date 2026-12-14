import re  # регулярные выражения для очистки номера телефона
from django import forms  # модуль форм Django
from django.contrib.auth.forms import UserCreationForm  # базовая форма регистрации
from django.core.exceptions import ValidationError  # исключение ошибки валидации
from .models import CustomUser  # кастомная модель пользователя


class CustomUserCreationForm(UserCreationForm):  # форма регистрации нового покупателя
    first_name = forms.CharField(max_length=30, required=True, label="Имя")
    last_name = forms.CharField(max_length=30, required=True, label="Фамилия")
    email = forms.EmailField(required=True, label="Электронная почта (Email)")
    phone = forms.CharField(max_length=20, required=True, label="Контактный телефон",
                            help_text="Например: +7 (999) 123-45-67 или 89991234567",)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False, label="Адрес доставки")

    class Meta(UserCreationForm.Meta):  # наследуем мета-настройки
        model = CustomUser  # привязываем к нашей модели
        fields = ('username', 'first_name', 'last_name', 'email', 'phone', 'address')

    def clean_phone(self):  # проверка и нормализация телефона
        phone = self.cleaned_data.get('phone', '').strip()  # убираем пробелы по краям
        digits_only = re.sub(r'\D', '', phone)  # оставляем только цифры

        if len(digits_only) != 11 or digits_only[0] not in ('7', '8'):  # должно быть ровно 11 цифр с 7 или 8
            raise ValidationError("Введите корректный номер мобильного телефона (11 цифр).")

        formatted_phone = f"+7{digits_only[1:]}"  # приводим к единому виду +7...

        if CustomUser.objects.filter(phone=formatted_phone).exists():  # проверяем, не занят ли номер
            raise ValidationError("Пользователь с таким номером телефона уже зарегистрирован.")

        return formatted_phone  # возвращаем отформатированный номер

    def clean_email(self):  # проверка корректности и уникальности email
        email = self.cleaned_data.get('email', '').strip().lower()  # приводим к нижнему регистру
        if '@' not in email:  # проверяем наличие символа @
            raise ValidationError("Адрес электронной почты должен содержать символ @.")

        local_part, domain = email.split('@', 1)  # делим на имя ящика и домен
        if len(local_part) < 2:  # имя до @ не короче 2 символов
            raise ValidationError("Имя почтового ящика (до знака @) должно содержать не менее 2 символов.")
        if '.' not in domain or len(domain.split('.')[-1]) < 2:  # проверяем доменную зону с точкой
            raise ValidationError("Укажите корректный почтовый домен.")

        if CustomUser.objects.filter(email=email).exists():  # проверка уникальности почты в БД
            raise ValidationError("Пользователь с таким адресом электронной почты уже зарегистрирован.")
        return email  # возвращаем чистый email


class UserProfileForm(forms.ModelForm):  # форма редактирования профиля
    class Meta:  # настройки формы
        model = CustomUser  # модель пользователя
        fields = ('first_name', 'last_name', 'email', 'phone', 'address')  # редактируемые поля
        labels = {  # русские подписи полей
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Электронная почта',
            'phone': 'Контактный телефон',
            'address': 'Адрес доставки',
        }
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_phone(self):  # проверка телефона при обновлении профиля
        phone = self.cleaned_data.get('phone', '').strip()  # убираем пробелы
        digits_only = re.sub(r'\D', '', phone)  # вырезаем всё кроме цифр

        if len(digits_only) != 11 or digits_only[0] not in ('7', '8'):  # проверка длины и первой цифры
            raise ValidationError("Номер телефона должен содержать 11 цифр.")

        formatted_phone = f"+7{digits_only[1:]}"  # приводим к виду +7...

        if CustomUser.objects.filter(phone=formatted_phone).exclude(pk=self.instance.pk).exists():  # ищем дубликаты у других юзеров
            raise ValidationError("Этот номер телефона уже используется другим пользователем.")

        return formatted_phone  # возвращаем телефон

    def clean_email(self):  # проверка email при обновлении профиля
        email = self.cleaned_data.get('email', '').strip().lower()  # приводим к нижнему регистру
        if '@' not in email:  # проверка наличия @
            raise ValidationError("Адрес электронной почты должен содержать символ @.")

        local_part, domain = email.split('@', 1)  # разбиваем на ящик и домен
        if len(local_part) < 2:  # проверка длины имени ящика
            raise ValidationError("Имя почтового ящика (до знака @) должно содержать не менее 2 символов.")
        if '.' not in domain or len(domain.split('.')[-1]) < 2:  # проверка корректности домена
            raise ValidationError("Укажите корректный почтовый домен.")

        # проверяем уникальность почты, исключая текущего пользователя
        if CustomUser.objects.filter(email=email).exclude(pk=self.instance.pk).exists():  # исключаем свой ID из поиска
            raise ValidationError("Пользователь с таким адресом электронной почты уже зарегистрирован.")

        return email  # возвращаем email