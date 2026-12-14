"""
ASGI config for config project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/asgi/
"""

import os  # модуль для работы с переменными окружения

from django.core.asgi import get_asgi_application  # инициализатор ASGI-приложения

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')  # указываем путь к настройкам

application = get_asgi_application()  # создаем объект ASGI для асинхронного сервера