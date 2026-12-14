from django.shortcuts import render, get_object_or_404  # рендеринг шаблонов и безопасный поиск объекта
from django.db.models import Q  # объект Q для сложных условий ИЛИ
from .models import Category, Product, Sport  # модели каталога
from django.db.models import Count  # агрегатная функция подсчета
from orders.models import OrderItem  # позиции заказов для блока рекомендаций

def product_list(request, category_slug=None):  # витрина каталога с поиском и фильтрами
    category = None  # текущая выбранная категория
    categories = Category.objects.filter(parent=None)  # только корневые категории для меню слева
    products = Product.objects.filter(is_available=True)  # берем только доступные товары

    if category_slug:  # если выбрана конкретная категория
        category = get_object_or_404(Category, slug=category_slug)  # ищем ее в БД
        subcategories = category.children.all()  # получаем вложенные подкатегории
        if subcategories.exists():  # если подкатегории есть
            products = products.filter(Q(category=category) | Q(category__in=subcategories))  # показываем товары из них тоже
        else:  # если подкатегорий нет
            products = products.filter(category=category)  # берем только саму категорию

    query = request.GET.get('q')  # получаем поисковый запрос из строки поиска
    if query:  # если запрос не пустой
        products = products.filter(  # ищем без учета регистра
            Q(name__icontains=query) |  # в названии товара
            Q(description__icontains=query) |  # или в описании
            Q(sports__name__icontains=query)  # или в названии вида спорта
        ).distinct()  # убираем возможные дубликаты

    sport_name = request.GET.get('sport')  # получаем выбранный вид спорта
    if sport_name:  # если вид спорта задан
        products = products.filter(Q(sports__name__iexact=sport_name) | Q(sports__isnull=True)).distinct()  # спорт + универсальные товары

    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    if price_min:  # если указана минимальная цена
        products = products.filter(price__gte=price_min)  # фильтруем товары дороже или равно
    if price_max:  # если указана максимальная цена
        products = products.filter(price__lte=price_max)  # фильтруем товары дешевле или равно

    sort = request.GET.get('sort', 'new')  # параметр сортировки (по умолчанию новинки)
    if sort == 'price_asc':  # если по возрастанию цены
        products = products.order_by('price')  # сортируем от дешевых к дорогим
    elif sort == 'price_desc':  # если по убыванию цены
        products = products.order_by('-price')  # сортируем от дорогих к дешевым
    elif sort == 'name':  # если по алфавиту
        products = products.order_by('name')  # сортируем по имени А-Я
    else:  # иначе по новизне
        products = products.order_by('-created_at')

    sports_qs = Sport.objects.filter(products__is_available=True).distinct()  # виды спорта, где есть доступные товары

    context = {  # данные для передачи в шаблон
        'category': category,  # активная категория
        'categories': categories,  # дерево категорий
        'products': products,  # отфильтрованный список товаров
        'sports': sports_qs,  # список видов спорта для фильтра
        'current_sport': sport_name,  # текущий выбранный спорт
        'current_sort': sort,  # текущая сортировка
        'price_min': price_min or '',  # сохраняем мин. цену в поле ввода
        'price_max': price_max or '',  # сохраняем макс. цену в поле ввода
        'query': query or '',  # сохраняем поисковую фразу
    }
    return render(request, 'catalog/product_list.html', context)  # рендерим витрину каталога


def product_detail(request, id, slug):  # карточка товара и рекомендации
    product = get_object_or_404(Product, id=id, slug=slug, is_available=True)  # ищем товар по ID и slug

    order_ids = OrderItem.objects.filter(product=product).values_list('order_id', flat=True)  # ID заказов с этим товаром
    bought_together = Product.objects.filter(  # ищем сопутствующие товары по чекам
        order_items__order_id__in=order_ids,  # которые покупали в тех же заказах
        is_available=True  # которые есть в продаже
    ).exclude(id=product.id).annotate(  # исключаем сам товар
        times_bought=Count('order_items')  # сколько раз покупали вместе
    ).order_by('-times_bought')[:4]  # берем топ-4 по частоте

    recommended_products = list(bought_together)  # преобразование выборки в список

    if len(recommended_products) < 4:  # если в списке меньше 4 товаров
        needed = 4 - len(recommended_products)
        exclude_ids = [p.id for p in recommended_products] + [product.id]  # исключаем уже добавленные и текущий

        similar_products = Product.objects.filter(  # ищем похожие товары
            category=product.category,  # из той же категории
            is_available=True  # доступные к заказу
        ).exclude(id__in=exclude_ids).order_by('-created_at')[:needed]  # убираем дубли, берем новые

        recommended_products.extend(list(similar_products))  # дополняем список рекомендаций

    if len(recommended_products) < 4:  # если все еще меньше 4 товаров
        needed = 4 - len(recommended_products)
        exclude_ids = [p.id for p in recommended_products] + [product.id]  # список исключений

        latest_products = Product.objects.filter(  # берем просто свежие новинки
            is_available=True  # доступные в каталоге
        ).exclude(id__in=exclude_ids).order_by('-created_at')[:needed]  # сортируем по дате добавления

        recommended_products.extend(list(latest_products))  # завершаем заполнение блока рекомендаций

    context = {  # словарь контекста
        'product': product,  # данные основного товара
        'recommended_products': recommended_products,  # список рекомендаций
    }
    return render(request, 'catalog/product_detail.html', context)  # рендерим карточку товара

def contacts_view(request):  # страница контактов и пункта самовывоза
    return render(request, 'catalog/contacts.html')