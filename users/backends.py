from django.contrib.auth.backends import ModelBackend  # базовый класс бэкенда аутентификации
from django.contrib.auth import get_user_model  # получение активной модели пользователя
from django.db.models import Q  # объект Q для поиска по условию ИЛИ

UserModel = get_user_model()  # модель CustomUser


class EmailOrUsernameModelBackend(ModelBackend):  # вход по логину или почте
    def authenticate(self, request, username=None, password=None, **kwargs):  # проверка учетных данных
        if username is None:  # если логин не передан явно
            username = kwargs.get(UserModel.USERNAME_FIELD)  # берем из стандартного поля
        try:  # пробуем найти пользователя в базе
            user = UserModel.objects.get(Q(username__iexact=username) | Q(email__iexact=username))  # ищем по логину или email без учета регистра
        except UserModel.DoesNotExist:  # если такого пользователя нет
            return None  # отказываем во входе
        except UserModel.MultipleObjectsReturned:  # если нашлось несколько записей
            user = UserModel.objects.filter(Q(username__iexact=username) | Q(email__iexact=username)).order_by('id').first()  # берем первого по ID

        if user.check_password(password) and self.user_can_authenticate(user):  # проверяем пароль и допуск к входу
            if not user.is_active:  # дополнительная проверка активности аккаунта
                return None  # заблокированных не пускаем
            return user  # авторизация успешна
        return None  # пароль неверный или юзер неактивен