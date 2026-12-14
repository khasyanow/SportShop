from django.urls import path # импорт функции path для создания маршрутов URL
from . import views # импорт представлений текущего приложения cart

app_name = 'cart' # пространство имен приложения

urlpatterns = [
    path('', views.cart_detail, name='cart_detail'),
    path('add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('update/<int:product_id>/', views.cart_update_quantity, name='cart_update_quantity'),
    path('favorites/', views.favorite_list, name='favorite_list'),
    path('favorites/toggle/<int:product_id>/', views.favorite_toggle, name='favorite_toggle'),
]