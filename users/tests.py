from django.test import TestCase  # базовый класс для тестов
from django.urls import reverse  # получение URL по имени маршрута
from users.models import CustomUser  # модель пользователя
from catalog.models import Category, Product  # модели каталога
from cart.models import Favorite  # модель избранного
from decimal import Decimal  # тип для цены


class UserAuthAndRoleTests(TestCase):  # тесты пользователей и ролевой модели
    def setUp(self):  # подготовка тестовых аккаунтов и товара
        self.user = CustomUser.objects.create_user(  # обычный покупатель
            username='buyer1',
            password='StrongPassword2026!',
            email='buyer1@mail.ru',
            phone='+79991112233',
            first_name='Алексей'
        )
        self.blocked_user = CustomUser.objects.create_user(  # заблокированный пользователь
            username='blocked',
            password='StrongPassword2026!',
            email='blocked@mail.ru',
            phone='+79994445566',
            is_active=False  # снята галочка "Активный"
        )
        self.manager = CustomUser.objects.create_user(  # менеджер магазина
            username='manager',
            password='StrongPassword2026!',
            email='manager@mail.ru',
            phone='+79997778899',
            is_staff=True  # права доступа в админку
        )
        self.category = Category.objects.create(name='Мячи', slug='myachi')  # категория
        self.product = Product.objects.create(  # товар для теста избранного
            category=self.category, name='Баскетбольный мяч',
            slug='ball', price=Decimal('5000.00'), stock=5
        )

    def test_user_registration_and_phone_normalization(self):  # успешная регистрация и формат телефона
        response = self.client.post(reverse('users:register'), {
            'username': 'newbuyer',
            'first_name': 'Дмитрий',
            'last_name': 'Соколов',
            'email': 'dmitry@mail.ru',
            'phone': '8 (999) 555-44-33',
            'address': 'Москва, ул. Бауманская',
            'password1': 'SportPass2026!',
            'password2': 'SportPass2026!',
        })
        self.assertEqual(response.status_code, 302)  # после регистрации редирект в каталог
        new_user = CustomUser.objects.get(username='newbuyer')  # проверяем запись в БД
        self.assertEqual(new_user.phone, '+79995554433')  # телефон должен нормализоваться в +7...

    def test_login_by_username_and_email(self):  # авторизация по логину и по Email
        # вход по логину
        res1 = self.client.post(reverse('users:login'), {'username': 'buyer1', 'password': 'StrongPassword2026!'})
        self.assertEqual(res1.status_code, 302)  # успешный редирект
        self.assertTrue(res1.wsgi_request.user.is_authenticated)  # пользователь вошел

        self.client.logout()  # выходим

        # вход по Email
        res2 = self.client.post(reverse('users:login'), {'username': 'buyer1@mail.ru', 'password': 'StrongPassword2026!'})
        self.assertEqual(res2.status_code, 302)  # успешный редирект
        self.assertTrue(res2.wsgi_request.user.is_authenticated)  # пользователь вошел по почте

    def test_blocked_user_cannot_login(self):  # заблокированный юзер не может войти
        response = self.client.post(reverse('users:login'), {
            'username': 'blocked',
            'password': 'StrongPassword2026!'
        })
        self.assertEqual(response.status_code, 200)  # остается на странице входа с ошибкой
        self.assertFalse(response.wsgi_request.user.is_authenticated)  # вход запрещен

    def test_guest_favorites_migrated_on_login(self):  # перенос избранного гостя в БД при входе
        self.client.get(reverse('cart:favorite_toggle', args=[self.product.id]))  # гость лайкает товар
        self.assertEqual(self.client.session.get('favorites'), [self.product.id])  # лежит в сессии

        self.client.post(reverse('users:login'), {'username': 'buyer1', 'password': 'StrongPassword2026!'})  # логинится
        self.assertTrue(Favorite.objects.filter(user=self.user, product=self.product).exists())  # перенеслось в БД
        self.assertEqual(self.client.session.get('favorites'), [])  # сессия очищена

    def test_role_access_control(self):  # разграничение прав: гость, покупатель, менеджер
        # гость пытается открыть профиль -> редирект на вход
        res_guest = self.client.get(reverse('users:profile'))
        self.assertEqual(res_guest.status_code, 302)
        self.assertIn('/users/login/', res_guest.url)

        # покупатель пытается зайти в админку -> редирект на форму входа админки (доступ закрыт)
        self.client.force_login(self.user)
        res_buyer = self.client.get('/admin/')
        self.assertEqual(res_buyer.status_code, 302)

        # менеджер заходит в админку -> 200 OK
        self.client.force_login(self.manager)
        res_manager = self.client.get('/admin/')
        self.assertEqual(res_manager.status_code, 200)