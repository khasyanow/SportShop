from .cart import Cart # класс корзины
from .models import Favorite # модель избранного


def cart(request): # контекстный процессор корзины
    cart_obj = Cart(request) # получаем корзину из сессии
    # список ID товаров, которые уже лежат в корзине (числа)
    cart_product_ids = [int(p_id) for p_id in cart_obj.cart.keys() if str(p_id).isdigit()]
    return { # возвращаем переменные в шаблоны
        'cart': cart_obj, # объект корзины
        'cart_product_ids': cart_product_ids # список ID в корзине
    }


def favorites(request): # контекстный процессор избранного
    if request.user.is_authenticated: # если пользователь авторизован
        fav_ids = list(Favorite.objects.filter(user=request.user).values_list('product_id', flat=True)) # берем ID из базы
    else: # если это гость
        fav_ids = request.session.get('favorites', []) # берем ID из сессии
    return {'favorite_product_ids': fav_ids} # передаем список ID во все шаблоны