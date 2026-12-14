from django.urls import path  # функция для задания URL-маршрутов
from . import views  # представления заказов

app_name = 'orders'  # пространство имен приложения

urlpatterns = [  # список маршрутов заказов
    path('create/', views.order_create, name='order_create'),
    path('history/', views.order_list, name='order_list'),
    path('<int:order_id>/', views.order_detail, name='order_detail'),
]