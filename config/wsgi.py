"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os  # модуль для работы с переменными окружения

from django.core.wsgi import get_wsgi_application  # инициализатор WSGI-приложения

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')  # путь к файлу настроек Django

application = get_wsgi_application()  # точка входа для веб-сервера (Nginx)