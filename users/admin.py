from django.contrib import admin  # модуль админ-панели Django
from django.contrib.auth.admin import UserAdmin  # стандартный класс управления юзерами
from .models import CustomUser  # переопределенная модель пользователя


@admin.register(CustomUser)  # регистрируем модель в админке
class CustomUserAdmin(UserAdmin):  # расширяем стандартную админку пользователей
    fieldsets = UserAdmin.fieldsets + (  # добавляем секцию при редактировании юзера
        ("Дополнительная информация", {"fields": ("phone", "address")}),  # поля телефона и адреса
    )
    add_fieldsets = UserAdmin.add_fieldsets + (  # добавляем секцию при создании юзера
        ("Дополнительная информация", {"fields": ("phone", "address")}),  # поля телефона и адреса
    )
    list_display = ["username", "email", "phone", "is_staff", "is_active"]  # колонки в списке пользователей