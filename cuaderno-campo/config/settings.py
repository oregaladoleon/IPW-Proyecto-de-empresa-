"""Configuración del MVP «Cuaderno de campo digital» (SolucionesNorte).

Es una maqueta navegable para clase: no usa base de datos. Los datos de ejemplo
están en cuaderno/datos.py y lo que se anota en la demo se guarda en la sesión.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Clave y DEBUG válidos solo para desarrollo en local.
SECRET_KEY = "clave-de-demostracion-no-usar-en-produccion"
DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

INSTALLED_APPS = [
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "cuaderno",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.messages.context_processors.messages",
                "cuaderno.contexto.perfil_activo",
            ],
        },
    },
]

# Sin base de datos: las sesiones se guardan en ficheros temporales.
DATABASES = {}
SESSION_ENGINE = "django.contrib.sessions.backends.file"
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
MESSAGE_STORAGE = "django.contrib.messages.storage.session.SessionStorage"

LANGUAGE_CODE = "es"
TIME_ZONE = "Atlantic/Canary"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
