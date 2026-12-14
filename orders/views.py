from django.shortcuts import render, redirect, get_object_or_404  # хелперы ответов и поиска
from django.contrib.auth.decorators import login_required  # проверка авторизации пользователя
from django.contrib import messages  # модуль всплывающих уведомлений
from django.db import transaction  # менеджер транзакций БД
from cart.cart import Cart  # класс корзины
from .models import Order, OrderItem  # модели заказа и позиций
from .forms import OrderCreateForm  # форма оформления заказа


@login_required  # пускаем только авторизованных покупателей
def order_create(request):  # контроллер оформления заказа
    cart = Cart(request)  # получаем корзину из сессии
    if len(cart) == 0:  # если корзина пуста
        messages.warning(request, "Ваша корзина пуста. Нечего оформлять.")
        return redirect('catalog:product_list')

    if request.method == 'POST':  # если форму отправили на сохранение
        form = OrderCreateForm(request.POST)  # заполняем форму данными из POST
        if form.is_valid():  # проверка валидности полей
            with transaction.atomic():  # открываем единую атомарную транзакцию БД
                order = form.save(commit=False)  # создаем объект заказа без сохранения
                order.user = request.user  # привязываем текущего покупателя
                order.total_cost = cart.get_total_price()  # фиксируем итоговую сумму
                order.save()  # сохраняем заказ в БД

                for item in cart:  # перебираем все позиции корзины
                    product = item['product']
                    quantity = item['quantity']

                    if product.stock >= quantity:  # проверяем достаточность на складе
                        product.stock -= quantity  # списываем остаток
                        product.save()  # обновляем остаток в таблице товаров
                    else:  # если товара не хватило
                        messages.error(request, f"К сожалению, товара '{product.name}' недостаточно на складе.")
                        transaction.set_rollback(True)  # откатываем всю транзакцию назад
                        return redirect('cart:cart_detail')

                    OrderItem.objects.create(  # создаем позицию чека
                        order=order,  # ссылка на заказ
                        product=product,  # ссылка на товар
                        price=item['price'],  # цена на момент покупки
                        quantity=quantity  # количество штук
                    )

                cart.clear()  # очищаем корзину после успешного заказа

            messages.success(request, f"Заявка №{order.id} успешно сформирована и передана менеджеру!")
            return render(request, 'orders/order_success.html', {'order': order})  # экран успешного заказа
    else:  # если открыли страницу впервые (GET-запрос)
        initial_data = {  # предзаполняем форму данными из профиля
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
            'phone': request.user.phone,
            'address': request.user.address,
        }
        form = OrderCreateForm(initial=initial_data)  # создаем форму с начальными данными

    return render(request, 'orders/order_create.html', {'cart': cart, 'form': form})  # рендерим страницу оформления


@login_required  # только для авторизованных
def order_list(request):  # история заказов пользователя
    orders = Order.objects.filter(user=request.user)  # выбираем только заказы текущего клиента
    return render(request, 'orders/order_list.html', {'orders': orders})  # рендерим список заказов


@login_required  # только для авторизованных
def order_detail(request, order_id):  # детальный чек конкретного заказа
    order = get_object_or_404(Order, id=order_id, user=request.user)  # проверяем владельца заказа
    return render(request, 'orders/order_detail.html', {'order': order})  # рендерим страницу заказа