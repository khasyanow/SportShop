from django.shortcuts import render, redirect, get_object_or_404  # базовые хелперы ответов
from django.views.decorators.http import require_POST  # декоратор для разрешения только POST
from django.http import JsonResponse  # формирование JSON-ответа
from catalog.models import Product  # модель товара
from .cart import Cart  # класс корзины
from .models import Favorite  # модель избранного


def cart_detail(request):  # страница просмотра корзины
    cart = Cart(request)  # достаем корзину из сессии
    return render(request, 'cart/cart_detail.html', {'cart': cart})


@require_POST  # принимаем только POST-запросы
def cart_add(request, product_id):  # добавление товара в корзину
    cart = Cart(request)  # инициализируем корзину
    product = get_object_or_404(Product, id=product_id)  # ищем товар или 404
    quantity = int(request.POST.get('quantity', 1))  # берем количество из запроса
    cart.add(product=product, quantity=quantity)  # добавляем товар в корзину

    # Если запрос асинхронный (AJAX) — отдаем JSON
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax'):
        return JsonResponse({
            'success': True,
            'cart_total_items': len(cart),
            'cart_total_price': f"{float(cart.get_total_price()):,.2f}".replace(',', ' '),
            'message': f"«{product.name}» добавлен в корзину!"
        })

    return redirect('cart:cart_detail')  # обычное перенаправление если без JS


@require_POST  # принимаем только POST-запросы
def cart_update_quantity(request, product_id):  # обновление количества товара в корзине
    cart = Cart(request)  # получаем корзину
    product = get_object_or_404(Product, id=product_id)  # ищем товар в БД

    try:  # пробуем преобразовать переданное число
        quantity = int(request.POST.get('quantity', 1))  # преобразуем в целое число
    except (ValueError, TypeError):  # если пришли некорректные данные (буквы, например)
        quantity = 1  # сбрасываем на минимум

    # не меньше 1 и не больше остатка на складе
    if quantity > product.stock:  # если запросили больше остатка
        quantity = product.stock  # ограничиваем максимумом на складе
    elif quantity < 1:  # если ввели ноль или меньше
        quantity = 1  # ставим единицу

    cart.add(product=product, quantity=quantity, override_quantity=True)  # перезаписываем количество в сессии

    item_total = float(product.price * quantity)

    return JsonResponse({  # отдаем JSON для обновления интерфейса
        'success': True,
        'quantity': quantity,
        'item_total_price': f"{item_total:,.2f}".replace(',', ' ') + ' ₽',
        'cart_total_price': f"{float(cart.get_total_price()):,.2f}".replace(',', ' ') + ' ₽',
        'cart_total_items': len(cart)
    })


@require_POST  # принимаем только POST-запросы
def cart_remove(request, product_id):  # удаление позиции из корзины
    cart = Cart(request)  # получаем корзину
    product = get_object_or_404(Product, id=product_id)  # находим товар
    cart.remove(product)  # удаляем товар из сессии
    return redirect('cart:cart_detail')  # возвращаем на страницу корзины


def favorite_list(request):  # страница списка избранных товаров
    if request.user.is_authenticated:  # для авторизованных берем из БД
        favorites = Favorite.objects.filter(user=request.user).select_related('product')  # запрос с подгрузкой товара
        products = [fav.product for fav in favorites]  # собираем список товаров
    else:  # для гостей берем из сессии
        fav_ids = request.session.get('favorites', [])  # достаем список ID из сессии
        products = Product.objects.filter(id__in=fav_ids, is_available=True)  # фильтруем доступные товары

    return render(request, 'cart/favorites.html', {'products': products})  # отображаем шаблон избранного


def favorite_toggle(request, product_id):  # добавление/удаление из избранного
    product = get_object_or_404(Product, id=product_id)  # ищем товар
    product_id = int(product_id)  # приводим ID к числу
    is_favorite = False  # флаг текущего состояния

    if request.user.is_authenticated:  # если пользователь авторизован
        fav_item = Favorite.objects.filter(user=request.user, product=product).first()  # ищем запись в БД
        if fav_item:  # если уже в избранном
            fav_item.delete()  # удаляем запись
            is_favorite = False  # снимаем флаг
        else:  # если еще не добавлено
            Favorite.objects.create(user=request.user, product=product)  # создаем запись в БД
            is_favorite = True  # ставим флаг
        total_favorites = Favorite.objects.filter(user=request.user).count()  # считаем общее количество
    else:  # если гость
        favorites = request.session.get('favorites', [])  # берем список из сессии
        if product_id in favorites:  # если ID уже есть в списке
            favorites.remove(product_id)  # убираем его
            is_favorite = False  # снимаем флаг
        else:  # если ID нет в списке
            favorites.append(product_id)  # добавляем его
            is_favorite = True  # ставим флаг
        request.session['favorites'] = favorites  # записываем обратно в сессию
        request.session.modified = True  # помечаем сессию измененной
        total_favorites = len(favorites)  # считаем общее количество

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':  # если запрос через AJAX
        return JsonResponse({
            'success': True,
            'is_favorite': is_favorite,  # актуальное состояние сердечка
            'total_favorites': total_favorites  # счетчик в шапке
        })

    return redirect(request.META.get('HTTP_REFERER', 'catalog:product_list'))  # перенаправление назад если без JS