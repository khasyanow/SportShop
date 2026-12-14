from django.urls import path # функция для задания маршрутов
from . import views # представления каталога

app_name = 'catalog' # пространство имен приложения

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('contacts/', views.contacts_view, name='contacts'),
    path('category/<slug:category_slug>/', views.product_list, name='product_list_by_category'),
    path('product/<int:id>/<slug:slug>/', views.product_detail, name='product_detail'),
]