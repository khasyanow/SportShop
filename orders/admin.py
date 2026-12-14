from django.contrib import admin  # модуль админ-панели Django
from .models import Order, OrderItem  # модели заказа и позиций


class OrderItemInline(admin.TabularInline):  # табличный блок товаров внутри карточки заказа
    model = OrderItem  # модель позиций чека
    raw_id_fields = ['product']  # выбор товара по ID вместо длинного выпадающего списка
    extra = 0  # не показывать пустые лишние строки
    readonly_fields = ['price']  # запрещаем менять историческую цену товара


@admin.register(Order)  # регистрация модели заказов в админке
class OrderAdmin(admin.ModelAdmin):  # настройки управления заказами для менеджера
    list_display = ['id', 'user', 'first_name', 'last_name', 'phone', 'status', 'total_cost', 'created_at']  # колонки реестра
    list_filter = ['status', 'created_at']  # боковые фильтры по статусу и дате
    date_hierarchy = 'created_at'  # панель навигации по датам сверху
    list_editable = ['status']  # быстрая смена статуса прямо в общем списке
    search_fields = ['id', 'first_name', 'last_name', 'phone', 'email']  # поля для поиска
    inlines = [OrderItemInline]  # встраиваем список купленных товаров в заказ
    readonly_fields = ['created_at', 'updated_at', 'total_cost']  # защита дат и суммы от правки