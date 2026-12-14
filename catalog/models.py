from django.db import models  # модуль моделей Django ORM
from django.urls import reverse  # генерация URL по имени маршрута


class Category(models.Model):  # модель категории товаров
    name = models.CharField(max_length=200, verbose_name="Название категории")
    slug = models.SlugField(max_length=200, unique=True, verbose_name="URL-идентификатор (slug)")  # уникальный ЧПУ
    parent = models.ForeignKey(  # ссылка на родительскую категорию для дерева
        'self', on_delete=models.CASCADE, null=True, blank=True,  # может быть пустой (корневая)
        related_name='children', verbose_name="Родительская категория"  # имя для получения подкатегорий
    )

    class Meta:  # метаданные модели
        ordering = ['name']  # сортировка по алфавиту
        verbose_name = "Категория"  # название в единственном числе
        verbose_name_plural = "Категории"  # название во множественном числе

    def __str__(self):  # строковое представление категории
        if self.parent:  # если есть родительская категория
            return f"{self.parent.name} -> {self.name}"  # выводим иерархию
        return self.name  # иначе просто название

    def get_absolute_url(self):  # получение ссылки на категорию
        return reverse('catalog:product_list_by_category', args=[self.slug])  # собираем URL по slug


class Sport(models.Model):  # модель справочника видов спорта
    name = models.CharField(max_length=100, verbose_name="Вид спорта")
    slug = models.SlugField(max_length=100, unique=True)  # уникальный URL-идентификатор

    class Meta:  # метаданные модели
        ordering = ['name']  # сортировка по алфавиту
        verbose_name = "Вид спорта"  # название в единственном числе
        verbose_name_plural = "Виды спорта"  # название во множественном числе

    def __str__(self):  # строковое представление
        return self.name


class Product(models.Model):  # модель карточки товара
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE, verbose_name="Категория")  # связь с категорией
    name = models.CharField(max_length=250, verbose_name="Наименование товара")
    slug = models.SlugField(max_length=250, unique=True, verbose_name="URL-идентификатор (slug)")  # уникальный ЧПУ товара
    image = models.ImageField(upload_to='products/%Y/%m/%d', blank=True, verbose_name="Изображение")  # фото товара по датам
    description = models.TextField(blank=True, verbose_name="Описание")
    specifications = models.TextField(blank=True, verbose_name="Технические характеристики")

    sports = models.ManyToManyField(Sport, blank=True, related_name='products', verbose_name="Виды спорта",  # связь многие-ко-многим со спортом
                                    help_text="Оставьте пустым, если товар универсальный")  # подсказка в админке

    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена (руб.)")
    stock = models.PositiveIntegerField(default=0, verbose_name="Остаток на складе")
    is_available = models.BooleanField(default=True, verbose_name="Доступен для заказа")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:  # метаданные таблицы товаров
        ordering = ['-created_at']  # сначала новые товары
        indexes = [  # индексы для ускорения поиска в БД
            models.Index(fields=['id', 'slug']),  # составной индекс по ID и slug
            models.Index(fields=['name']),  # индекс для быстрого поиска по названию
            models.Index(fields=['-created_at']),  # индекс для сортировки новинок
        ]
        verbose_name = "Товар"  # название в единственном числе
        verbose_name_plural = "Товары"  # название во множественном числе

    def __str__(self):  # строковое представление товара
        return self.name

    def get_absolute_url(self):  # получение ссылки на карточку товара
        return reverse('catalog:product_detail', args=[self.id, self.slug])  # собираем URL по ID и slug