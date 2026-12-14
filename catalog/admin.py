from django.contrib import admin  # модуль админ-панели Django
from .models import Category, Product, Sport  # модели каталога


@admin.register(Category)  # регистрация категорий в админке
class CategoryAdmin(admin.ModelAdmin):  # настройки отображения категорий
    list_display = ['name', 'parent', 'slug']  # колонки в списке
    prepopulated_fields = {'slug': ('name',)}  # автозаполнение slug из названия
    search_fields = ['name']  # поиск по названию категории


@admin.register(Sport)  # регистрация видов спорта
class SportAdmin(admin.ModelAdmin):  # настройки отображения видов спорта
    list_display = ['name', 'slug']  # колонки в списке
    prepopulated_fields = {'slug': ('name',)}  # автозаполнение slug


@admin.register(Product)  # регистрация товаров в админке
class ProductAdmin(admin.ModelAdmin):  # настройки отображения товаров
    list_display = ['name', 'category', 'price', 'stock', 'is_available', 'updated_at']  # отображаемые колонки
    list_filter = ['is_available', 'category', 'created_at']  # боковые фильтры
    list_editable = ['price', 'stock', 'is_available']  # быстрое редактирование прямо в таблице
    prepopulated_fields = {'slug': ('name',)}  # автогенерация slug из названия
    search_fields = ['name', 'description']  # поиск по названию и описанию
    filter_horizontal = ['sports']  # удобный двойной виджет выбора видов спорта