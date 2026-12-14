from django.contrib.auth.models import AbstractUser  # базовый класс пользователя Django
from django.db import models  # модуль полей БД


class CustomUser(AbstractUser):  # расширяем стандартного пользователя своими полями
    phone = models.CharField(max_length=20, blank=True, verbose_name="Номер телефона")
    address = models.TextField(blank=True, verbose_name="Адрес доставки")

    class Meta:  # метаданные модели
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):  # строковое представление
        return self.username