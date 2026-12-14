from django.urls import path  # функция для задания URL-маршрутов
from . import views  # представления пользователей

app_name = 'users'  # пространство имен приложения

urlpatterns = [  # список маршрутов личного кабинета и входа
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('password-change/', views.password_change_view, name='password_change'),
]