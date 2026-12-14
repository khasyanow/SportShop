from decimal import Decimal  # точный тип для цен
from django.test import TestCase  # базовый класс тестов
from django.urls import reverse  # получение URL по имени
from catalog.models import Category, Product  # модели каталога


class CartAndFavoritesTests(TestCase):  # тесты корзины, граничных значений и избранного
    def setUp(self):  # создаем категорию и товар с остатком 5 шт
        self.category = Category.objects.create(name='Гантели', slug='ganteli')
        self.product = Product.objects.create(
            category=self.category,
            name='Гантели 40 кг',
            slug='ganteli-40',
            price=Decimal('10000.00'),
            stock=5
        )

    def test_ajax_add_to_cart(self):  # тест асинхронного добавления в корзину (JSON)
        response = self.client.post(
            reverse('cart:cart_add', args=[self.product.id]),
            {'quantity': 2},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'  # имитируем запрос Fetch API
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['cart_total_items'], 2)
        self.assertEqual(data['cart_total_price'], '20 000.00')

    def test_cart_quantity_boundary_values(self):  # граничные значения количества (меньше 1 и больше остатка)
        # Добавляем 1 шт
        self.client.post(reverse('cart:cart_add', args=[self.product.id]), {'quantity': 1})

        # Попытка поставить 0 или отрицательное число -> корректируется на 1
        res_zero = self.client.post(
            reverse('cart:cart_update_quantity', args=[self.product.id]),
            {'quantity': 0},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(res_zero.json()['quantity'], 1)

        # Попытка поставить 10 при остатке 5 -> ограничивается доступными 5 шт.
        res_over = self.client.post(
            reverse('cart:cart_update_quantity', args=[self.product.id]),
            {'quantity': 10},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(res_over.json()['quantity'], 5)
        self.assertEqual(res_over.json()['item_total_price'], '50 000.00 ₽')

    def test_cart_remove_item(self):  # удаление позиции из корзины
        self.client.post(reverse('cart:cart_add', args=[self.product.id]), {'quantity': 1})
        response = self.client.post(reverse('cart:cart_remove', args=[self.product.id]))
        self.assertEqual(response.status_code, 302)  # редирект обратно в корзину
        res_page = self.client.get(reverse('cart:cart_detail'))
        self.assertContains(res_page, 'Ваша корзина пуста')

    def test_ajax_favorite_toggle(self):  # добавление и удаление из избранного по AJAX
        url = reverse('cart:favorite_toggle', args=[self.product.id])

        # Первый клик -> добавлено
        res_add = self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertTrue(res_add.json()['is_favorite'])
        self.assertEqual(res_add.json()['total_favorites'], 1)

        # Второй клик -> удалено
        res_remove = self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertFalse(res_remove.json()['is_favorite'])
        self.assertEqual(res_remove.json()['total_favorites'], 0)