from decimal import Decimal  # точный тип для работы с деньгами
from django.conf import settings  # настройки проекта
from catalog.models import Product  # модель товара


class Cart:  # класс виртуальной корзины на сессиях
    def __init__(self, request):  # инициализация корзины
        self.session = request.session  # запоминаем текущую сессию
        cart = self.session.get('cart')  # пробуем достать корзину из сессии
        if not cart:  # если корзины еще нет
            cart = self.session['cart'] = {}  # создаем пустой словарь в сессии
        self.cart = cart  # сохраняем ссылку на словарь корзины

    def add(self, product, quantity=1, override_quantity=False):  # добавление или обновление товара
        product_id = str(product.id)  # ключ в сессии должен быть строкой
        if product_id not in self.cart:  # если товара еще нет в корзине

            self.cart[product_id] = {  # создаем новую позицию
                'quantity': 0,  # начальное количество
                'price': str(product.price)  # цену храним строкой для JSON
            }

        if override_quantity:  # если нужно перезаписать количество
            self.cart[product_id]['quantity'] = quantity  # ставим переданное значение
        else:  # иначе прибавляем
            self.cart[product_id]['quantity'] += quantity  # увеличиваем количество

        if self.cart[product_id]['quantity'] > product.stock:  # проверка остатка на складе
            self.cart[product_id]['quantity'] = product.stock  # не даем положить больше остатка

        self.save()  # сохраняем сессию

    def remove(self, product):  # удаление товара из корзины
        product_id = str(product.id)  # приводим ID к строке
        if product_id in self.cart:  # если товар есть в корзине
            del self.cart[product_id]  # удаляем позицию
            self.save()  # сохраняем изменения

    def save(self):  # сохранение сессии
        self.session.modified = True  # помечаем сессию как измененную для Django

    def __iter__(self):  # итератор для перебора корзины в цикле
        product_ids = self.cart.keys()  # берем все ID товаров из корзины
        products = Product.objects.filter(id__in=product_ids)  # достаем объекты товаров из БД
        cart_copy = self.cart.copy()  # делаем копию словаря

        for product in products:  # привязываем объекты товаров
            cart_copy[str(product.id)]['product'] = product  # кладем объект товара в копию

        for item in cart_copy.values():  # перебираем позиции в корзине
            item['price'] = Decimal(item['price'])  # переводим в Decimal
            item['total_price'] = item['price'] * item['quantity']  # считаем сумму за позицию
            yield item  # отдаем элемент в генератор

    def __len__(self):  # подсчет общего числа товаров в штуках
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):  # расчет общей суммы корзины
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):  # очистка корзины после оформления заказа
        del self.session['cart']  # удаляем корзину из сессии
        self.save()  # фиксируем изменения