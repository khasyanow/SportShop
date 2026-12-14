from django.db import models  # модуль моделей Django ORM
from django.conf import settings  # настройки проекта
from catalog.models import Product  # модель товара


class Order(models.Model):  # модель клиентского заказа
    STATUS_CHOICES = (  # список допустимых статусов исполнения
        ('CREATED', 'Создан'),
        ('PROCESSING', 'В обработке'),
        ('COMPLETED', 'Завершен'),
        ('CANCELLED', 'Отменен'),
    )

    user = models.ForeignKey(  # связь с покупателем
        settings.AUTH_USER_MODEL,  # модель пользователя
        on_delete=models.CASCADE,  # каскадное удаление при удалении юзера
        related_name='orders',  # обратная связь user.orders
        verbose_name="Покупатель"  # подпись поля
    )
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    address = models.TextField(verbose_name="Адрес доставки")
    comment = models.TextField(blank=True, verbose_name="Комментарий к заказу")
    status = models.CharField(  # текущий статус заявки
        max_length=20,  # макс длина кода статуса
        choices=STATUS_CHOICES,  # выбор из списка статусов
        default='CREATED',  # статус по умолчанию при создании
        verbose_name="Статус заказа"  # подпись поля
    )
    total_cost = models.DecimalField(  # итоговая стоимость заказа
        max_digits=10,  # всего цифр
        decimal_places=2,  # знаков после запятой
        default=0,  # значение по умолчанию
        verbose_name="Итоговая сумма (руб.)"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:  # метаданные
        ordering = ['-created_at']  # сортировка от новых заказов к старым
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self):  # строковое представление заказа
        return f"Заказ №{self.id} от {self.created_at.strftime('%d.%m.%Y')}"


class OrderItem(models.Model):  # модель отдельной позиции в чеке заказа
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name="Заказ")  # ссылка на заказ
    product = models.ForeignKey(Product, related_name='order_items', on_delete=models.PROTECT, verbose_name="Товар")  # защита товара от удаления
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена на момент покупки")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")

    class Meta:  # метаданные модели
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):  # строковое представление позиции
        return f"{self.product.name} (x{self.quantity})"

    def get_cost(self):  # расчет стоимости одной строки чека
        return self.price * self.quantity