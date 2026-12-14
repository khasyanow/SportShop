from django.contrib import admin # модуль админ-панели Django
from .models import Favorite # модель избранных товаров


@admin.register(Favorite) # регистрация модели в админке
class FavoriteAdmin(admin.ModelAdmin): # настройки отображения в админке
    list_display = ['user', 'product', 'created_at']  # колонки в таблице списка
    search_fields = ['user__username', 'product__name'] # поля для поиска