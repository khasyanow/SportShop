from django.db import models  # модуль моделей Django ORM
from django.conf import settings  # настройки проекта
from catalog.models import Product  # модель товара


class Favorite(models.Model):  # модель избранных товаров пользователя
    user = models.ForeignKey(  # связь с пользователем
        settings.AUTH_USER_MODEL,  # кастомная модель пользователя
        on_delete=models.CASCADE,  # удаляем избранное при удалении пользователя
        related_name='favorites',  # имя обратной связи
        verbose_name="Пользователь"  # подпись поля в админке
    )
    product = models.ForeignKey(  # связь с товаром
        Product,  # модель товара из каталога
        on_delete=models.CASCADE,  # удаляем запись при удалении товара
        related_name='favorited_by',  # имя обратной связи
        verbose_name="Товар"  # подпись поля в админке
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")

    class Meta:  # метаданные таблицы
        verbose_name = "Избранный товар"  # название в единственном числе
        verbose_name_plural = "Избранные товары"  # название во множественном числе
        unique_together = ('user', 'product')  # один и тот же товар нельзя добавить дважды

    def __str__(self):  # строковое представление записи для админки и отладки
        return f"{self.user.username} -> {self.product.name}"