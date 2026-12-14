from django.shortcuts import render, redirect  # рендеринг шаблонов и перенаправления
from django.contrib.auth import login, logout  # функции входа и выхода из сессии
from django.contrib.auth.forms import AuthenticationForm  # стандартная форма авторизации
from django.contrib.auth.decorators import login_required  # декоратор защиты от гостей
from django.contrib import messages  # модуль всплывающих уведомлений
from django.contrib.auth.forms import PasswordChangeForm  # форма безопасной смены пароля
from django.contrib.auth import update_session_auth_hash  # обновление сессии при смене пароля
from django.db.models import Q  # объект Q для условий ИЛИ
from .models import CustomUser  # модель пользователя
from cart.models import Favorite  # модель избранного для переноса из сессии
from catalog.models import Product  # модель товара
from .forms import CustomUserCreationForm, UserProfileForm  # формы регистрации и профиля

def _migrate_session_favorites(request, user):  # перенос гостевого избранного в БД после входа
    session_favs = request.session.get('favorites', [])  # достаем список ID из сессии
    if session_favs:  # если в сессии были отложенные товары
        for product_id in session_favs:  # перебираем их ID
            product = Product.objects.filter(id=product_id, is_available=True).first()  # ищем доступный товар
            if product:  # если товар существует
                Favorite.objects.get_or_create(user=user, product=product)  # сохраняем в БД без дубликатов
        request.session['favorites'] = []  # очищаем временный список в сессии
        request.session.modified = True  # помечаем сессию измененной


def register_view(request):  # регистрация нового покупателя
    if request.user.is_authenticated:  # если уже авторизован
        return redirect('catalog:product_list')

    if request.method == 'POST':  # если отправили форму регистрации
        form = CustomUserCreationForm(request.POST)  # загружаем данные в форму
        if form.is_valid():  # проверяем все поля и валидаторы
            user = form.save()  # сохраняем нового пользователя в БД

            login(request, user, backend='users.backends.EmailOrUsernameModelBackend')  # сразу авторизуем его

            _migrate_session_favorites(request, user)  # переносим его гостевое избранное в БД

            messages.success(request, f"Добро пожаловать, {user.first_name}! Регистрация прошла успешно.")
            return redirect('catalog:product_list')
    else:  # при GET-запросе
        form = CustomUserCreationForm()  # создаем пустую форму
    return render(request, 'users/register.html', {'form': form})


def login_view(request):  # авторизация пользователя
    if request.user.is_authenticated:  # если пользователь уже в системе
        if not request.user.is_active:  # если его аккаунт заблокировали
            logout(request)  # принудительно разлогиниваем
            messages.error(request, "Ваша учетная запись была заблокирована администратором.")
            return redirect('users:login')
        return redirect('catalog:product_list')  # активного юзера отправляем в каталог

    if request.method == 'POST':  # если отправили логин и пароль
        form = AuthenticationForm(request, data=request.POST)  # проверяем форму авторизации
        if form.is_valid():  # если бэкенд подтвердил вход
            user = form.get_user()  # получаем объект пользователя
            login(request, user)  # создаем сессию авторизации

            _migrate_session_favorites(request, user)  # переносим избранное из гостевой сессии

            messages.success(request, f"С возвращением, {user.first_name or user.username}!")
            next_url = request.GET.get('next', 'catalog:product_list')  # берем адрес возврата или каталог
            return redirect(next_url)  # перенаправляем пользователя
        else:  # если вход не прошел
            username_input = request.POST.get('username')  # берем введенный логин или email
            user_exists = CustomUser.objects.filter(  # ищем пользователя в базе
                Q(username__iexact=username_input) | Q(email__iexact=username_input)  # по логину или почте
            ).first()  # берем первую запись

            if user_exists and not user_exists.is_active and user_exists.check_password(request.POST.get('password')):  # если пароль верный, но юзер заблокирован
                messages.error(request, "Ваша учетная запись заблокирована администратором магазина.")
            else:  # во всех остальных случаях
                messages.error(request, "Неверное имя пользователя/email или пароль.")
    else:  # при GET-запросе
        form = AuthenticationForm()  # создаем пустую форму входа
    return render(request, 'users/login.html', {'form': form})  # рендерим страницу авторизации

def logout_view(request):  # выход из учетной записи
    logout(request)  # завершаем сессию пользователя
    messages.info(request, "Вы вышли из учетной записи.")
    return redirect('catalog:product_list')


@login_required  # доступ только авторизованным
def profile_view(request):  # страница личных данных профиля
    if request.method == 'POST':  # если сохраняют изменения профиля
        form = UserProfileForm(request.POST, instance=request.user)  # привязываем к текущему юзеру
        if form.is_valid():  # если валидация прошла
            form.save()  # сохраняем новые данные в БД
            messages.success(request, "Данные вашего профиля успешно обновлены!")
            return redirect('users:profile')  # обновляем страницу профиля
    else:  # при GET-запросе
        form = UserProfileForm(instance=request.user)  # подставляем текущие данные в форму
    return render(request, 'users/profile.html', {'form': form})  # рендерим шаблон профиля


@login_required  # доступ только авторизованным
def password_change_view(request):  # безопасная смена пароля
    if request.method == 'POST':  # если отправили новый пароль
        form = PasswordChangeForm(user=request.user, data=request.POST)  # проверяем старый и новый пароли
        if form.is_valid():  # если все требования соблюдены
            user = form.save()  # хешируем и сохраняем новый пароль
            update_session_auth_hash(request, user)  # обновляем хеш сессии, чтобы не разлогинило
            messages.success(request, "Ваш пароль был успешно изменен!")
            return redirect('users:profile')  # возвращаем в профиль
        else:  # если допущена ошибка в пароле
            messages.error(request, "Пожалуйста, исправьте ошибки при вводе пароля.")
    else:  # при GET-запросе
        form = PasswordChangeForm(user=request.user)  # пустая форма смены пароля
    return render(request, 'users/password_change.html', {'form': form})  # рендерим страницу смены пароля