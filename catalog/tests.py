from decimal import Decimal  # точный тип для цен
from django.test import TestCase  # базовый класс тестов Django
from django.urls import reverse  # получение URL по имени
from users.models import CustomUser  # модель пользователя
from orders.models import Order, OrderItem  # модели заказов для проверки рекомендаций
from catalog.models import Category, Product, Sport  # модели каталога


class CatalogFilterTests(TestCase):  # тесты каталога, фильтров и рекомендаций
    def setUp(self):  # подготовка тестовых данных
        self.cat_parent = Category.objects.create(name='Тренажеры', slug='trenazhery')  # родительская категория
        self.cat_child = Category.objects.create(name='Кардио', slug='kardio', parent=self.cat_parent)  # подкатегория
        self.category = Category.objects.create(name='Экипировка', slug='ekipirovka')  # категория экипировки
        self.sport_box = Sport.objects.create(name='Бокс', slug='boks')  # вид спорта

        self.product_box = Product.objects.create(  # товар для бокса (5000 руб)
            category=self.category, name='Боксерские перчатки',
            slug='gloves', price=Decimal('5000.00'), stock=10
        )
        self.product_box.sports.add(self.sport_box)

        self.product_uni = Product.objects.create(  # универсальный товар (1000 руб)
            category=self.category, name='Спортивная бутылка',
            slug='bottle', price=Decimal('1000.00'), stock=20
        )

        self.product_treadmill = Product.objects.create(  # товар в подкатегории (50000 руб)
            category=self.cat_child, name='Беговая дорожка',
            slug='treadmill', price=Decimal('50000.00'), stock=3
        )

        self.product_hidden = Product.objects.create(  # недоступный товар
            category=self.category, name='Скрытый товар',
            slug='hidden', price=Decimal('3000.00'), stock=0, is_available=False
        )

    def test_6_filter_by_sport(self):  # тест фильтра по виду спорта
        response = self.client.get('/?sport=Бокс')
        self.assertContains(response, 'Боксерские перчатки')  # подходит по спорту
        self.assertContains(response, 'Спортивная бутылка')  # универсальный товар тоже виден

    def test_7_search_by_name(self):  # тест поиска по названию
        response = self.client.get('/?q=перчатки')
        self.assertContains(response, 'Боксерские перчатки')
        self.assertNotContains(response, 'Спортивная бутылка')

    def test_8_hierarchy_category_filter(self):  # при выборе родительской категории видны товары подкатегории
        response = self.client.get(reverse('catalog:product_list_by_category', args=[self.cat_parent.slug]))
        self.assertContains(response, 'Беговая дорожка')
        self.assertNotContains(response, 'Боксерские перчатки')

    def test_9_price_range_and_conflict(self):  # фильтр по цене и логический конфликт (от > до)
        # Корректный диапазон 1000 - 5000
        res_ok = self.client.get('/?price_min=1000&price_max=5000')
        self.assertContains(res_ok, 'Боксерские перчатки')
        self.assertContains(res_ok, 'Спортивная бутылка')
        self.assertNotContains(res_ok, 'Беговая дорожка')

        # Конфликт цен: От 5000, До 1000 -> пустая выдача
        res_empty = self.client.get('/?price_min=5000&price_max=1000')
        self.assertContains(res_empty, 'По вашему запросу товары не найдены')

    def test_10_unavailable_product_returns_404(self):  # скрытый товар недоступен на витрине и по прямой ссылке
        res_list = self.client.get('/')
        self.assertNotContains(res_list, 'Скрытый товар')

        res_detail = self.client.get(self.product_hidden.get_absolute_url())
        self.assertEqual(res_detail.status_code, 404)

    def test_11_hybrid_recommendation_algorithm(self):  # тест каскадного алгоритма рекомендаций
        user = CustomUser.objects.create_user(username='rec_user', password='Pass2026!', email='rec@mail.ru')
        order = Order.objects.create(
            user=user, first_name='Иван', last_name='Иванов',
            email='rec@mail.ru', phone='+79990001122', address='Москва'
        )
        # Имитируем совместную покупку перчаток и беговой дорожки
        OrderItem.objects.create(order=order, product=self.product_box, price=Decimal('5000.00'), quantity=1)
        OrderItem.objects.create(order=order, product=self.product_treadmill, price=Decimal('50000.00'), quantity=1)

        response = self.client.get(self.product_box.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        recs = response.context['recommended_products']
        # Первым в рекомендациях должен быть товар из совместной покупки (Беговая дорожка), а затем дополнение из каталога
        self.assertEqual(recs[0], self.product_treadmill)
        self.assertIn(self.product_uni, recs)
        self.assertNotIn(self.product_box, recs)  # сам просматриваемый товар не рекомендуется