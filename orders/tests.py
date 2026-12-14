from decimal import Decimal  # точный тип для денежных расчетов
from django.test import TestCase, RequestFactory  # базовые классы тестирования
from django.contrib.sessions.middleware import SessionMiddleware  # прослойка сессий для корзины
from django.urls import reverse  # получение URL по имени
from users.models import CustomUser  # модель пользователя
from users.forms import CustomUserCreationForm  # форма регистрации
from catalog.models import Category, Product  # модели каталога
from cart.cart import Cart  # класс корзины
from orders.models import Order, OrderItem  # модели заказа и позиций


class SportShopBusinessLogicTests(TestCase):  # модульные тесты моделей и корзины
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='testuser', password='password123',
            email='test@mail.ru', phone='+79991234567'
        )
        self.category = Category.objects.create(name='Тренажеры', slug='trenazhery')
        self.product = Product.objects.create(
            category=self.category,
            name='Беговая дорожка',
            slug='begovaya-dorozhka',
            price=Decimal('50000.00'),
            stock=5
        )
        self.factory = RequestFactory()

    def test_1_product_stock_and_price(self):  # проверка цены и остатка
        self.assertEqual(self.product.stock, 5)
        self.assertEqual(self.product.price, Decimal('50000.00'))
        self.assertTrue(self.product.is_available)

    def test_2_cart_calculation(self):  # расчет стоимости в корзине
        request = self.factory.get('/')
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()

        cart = Cart(request)
        cart.add(self.product, quantity=2)

        self.assertEqual(len(cart), 2)
        self.assertEqual(cart.get_total_price(), Decimal('100000.00'))

    def test_3_order_creation_and_stock_deduction(self):  # создание заказа и списание
        order = Order.objects.create(
            user=self.user,
            first_name='Иван',
            last_name='Иванов',
            phone='+79991234567',
            email='test@mail.ru',
            address='г. Москва, ул. Бауманская',
            total_cost=Decimal('50000.00')
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            price=self.product.price,
            quantity=1
        )

        self.product.stock -= 1
        self.product.save()

        self.product.refresh_from_db()
        self.assertEqual(order.status, 'CREATED')
        self.assertEqual(self.product.stock, 4)


class UserValidationTests(TestCase):  # тесты валидации формы регистрации
    def test_4_invalid_phone_rejected(self):  # отказ при коротком телефоне
        form_data = {
            'username': 'testuser2',
            'first_name': 'Петр',
            'last_name': 'Петров',
            'email': 'petr@mail.ru',
            'phone': '123'
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

    def test_5_invalid_email_rejected(self):  # отказ при неверном email
        form_data = {
            'username': 'testuser3',
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'email': 'bademail',
            'phone': '+79991234567'
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)


class OrderProcessIntegrationTests(TestCase):  # сквозные тесты транзакций, отката и безопасности
    def setUp(self):
        self.buyer1 = CustomUser.objects.create_user(
            username='buyer1', password='PassWord2026!',
            email='b1@mail.ru', phone='+79991111111',
            first_name='Иван', last_name='Иванов', address='ул. Ленина, 1'
        )
        self.buyer2 = CustomUser.objects.create_user(
            username='buyer2', password='PassWord2026!',
            email='b2@mail.ru', phone='+79992222222'
        )
        self.category = Category.objects.create(name='Штанги', slug='shtangi')
        self.product = Product.objects.create(
            category=self.category, name='Гриф олимпийский',
            slug='grif', price=Decimal('15000.00'), stock=5
        )

    def test_guest_cannot_checkout(self):  # гостя при оформлении перенаправляет на вход
        response = self.client.get(reverse('orders:order_create'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/users/login/', response.url)

    def test_empty_cart_cannot_checkout(self):  # с пустой корзиной оформление блокируется
        self.client.force_login(self.buyer1)
        response = self.client.get(reverse('orders:order_create'))
        self.assertEqual(response.status_code, 302)  # редирект в каталог

    def test_full_checkout_transaction_and_price_lock(self):  # полный сценарий заказа и фиксация цены
        self.client.force_login(self.buyer1)
        self.client.post(reverse('cart:cart_add', args=[self.product.id]), {'quantity': 2})

        response = self.client.post(reverse('orders:order_create'), {
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'phone': '+79991111111',
            'email': 'b1@mail.ru',
            'address': 'г. Москва, ул. Бауманская, 5',
            'comment': 'Позвонить за час'
        })
        self.assertEqual(response.status_code, 200)  # открылась страница успеха
        self.assertContains(response, 'принята')

        # Проверяем списание со склада (было 5, купили 2 -> стало 3)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

        # Проверяем, что корзина очистилась
        cart_res = self.client.get(reverse('cart:cart_detail'))
        self.assertContains(cart_res, 'Ваша корзина пуста')

        # Проверяем неизменность цены в чеке при изменении цены в каталоге
        order = Order.objects.first()
        self.product.price = Decimal('25000.00')  # подорожал в каталоге
        self.product.save()
        self.assertEqual(order.total_cost, Decimal('30000.00'))  # в чеке осталась старая сумма (2 * 15000)

    def test_transaction_rollback_when_stock_shortage(self):  # тест отката ACID при нехватке товара
        self.client.force_login(self.buyer1)
        # Покупатель положил в корзину 3 шт., пока на складе было 5
        self.client.post(reverse('cart:cart_add', args=[self.product.id]), {'quantity': 3})

        # Имитируем, что другой клиент успел выкупить товар и на складе осталась 1 шт.
        self.product.stock = 1
        self.product.save()

        # Покупатель пытается подтвердить заказ
        response = self.client.post(reverse('orders:order_create'), {
            'first_name': 'Иван', 'last_name': 'Иванов',
            'phone': '+79991111111', 'email': 'b1@mail.ru', 'address': 'Москва'
        })
        self.assertEqual(response.status_code, 302)  # возврат в корзину
        self.assertEqual(Order.objects.count(), 0)  # транзакция откатилась, заказ не создан!
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)  # остаток на складе не ушел в минус

    def test_idor_protection_on_order_detail(self):  # защита от просмотра чужого заказа
        order = Order.objects.create(
            user=self.buyer1, first_name='Иван', last_name='Иванов',
            phone='+79991111111', email='b1@mail.ru', address='Москва', total_cost=Decimal('15000.00')
        )
        # Второй покупатель пытается открыть чек первого покупателя
        self.client.force_login(self.buyer2)
        response = self.client.get(reverse('orders:order_detail', args=[order.id]))
        self.assertEqual(response.status_code, 404)  # доступ закрыт ошибкой 404