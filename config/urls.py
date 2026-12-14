from django.contrib import admin  # модуль админки
from django.urls import path, include  # маршрутизация и подключение URL приложений
from django.conf import settings  # глобальные настройки проекта
from django.conf.urls.static import static  # раздача медиафайлов при разработке

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('users.urls', namespace='users')),
    path('cart/', include('cart.urls', namespace='cart')),
    path('orders/', include('orders.urls', namespace='orders')),
    path('', include('catalog.urls', namespace='catalog')),
]

if settings.DEBUG: # если включен режим отладки, то отдаем картинки из папки media
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)