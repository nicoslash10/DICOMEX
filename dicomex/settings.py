"""
Configuracion del proyecto DICOMEX.
"""

import os
from pathlib import Path
from dotenv import load_dotenv


# ---------------- Directorio principal ----------------

BASE_DIR = Path(__file__).resolve().parent.parent


# ---------------- Variables de entorno ----------------

load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.getenv('SECRET_KEY')

DEBUG = os.getenv('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = os.getenv(
	'ALLOWED_HOSTS', '127.0.0.1,localhost'
).split(',')


# ---------------- Aplicaciones ----------------

INSTALLED_APPS = [
	'django.contrib.admin',
	'django.contrib.auth',
	'django.contrib.contenttypes',
	'django.contrib.sessions',
	'django.contrib.messages',
	'django.contrib.staticfiles',

	# Aplicaciones del proyecto
	'catalogo',
	'administrador',
	'autenticacion',
	'carrito',
	'cotizaciones',
	'usuarios',

	# Librerias externas
	'crispy_forms',
	'crispy_bootstrap5',
]


# ---------------- Middleware ----------------

MIDDLEWARE = [
	'django.middleware.security.SecurityMiddleware',
	'django.contrib.sessions.middleware.SessionMiddleware',
	'django.middleware.common.CommonMiddleware',
	'django.middleware.csrf.CsrfViewMiddleware',
	'django.contrib.auth.middleware.AuthenticationMiddleware',
	'django.contrib.messages.middleware.MessageMiddleware',
	'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# ---------------- Rutas del proyecto ----------------

ROOT_URLCONF = 'dicomex.urls'


# ---------------- Templates ----------------

TEMPLATES = [
	{
		'BACKEND': 'django.template.backends.django.DjangoTemplates',
		'DIRS': [],
		'APP_DIRS': True,
		'OPTIONS': {
			'context_processors': [
				'django.template.context_processors.request',
				'django.contrib.auth.context_processors.auth',
				'django.contrib.messages.context_processors.messages',
			],
		},
	},
]


WSGI_APPLICATION = 'dicomex.wsgi.application'


# ---------------- Base de datos ----------------

DB_ENGINE = os.getenv('DB_ENGINE', 'sqlite')


if DB_ENGINE == 'postgresql':

	DATABASES = {
		'default': {
			'ENGINE': 'django.db.backends.postgresql',
			'NAME': os.getenv('DB_NAME', 'dicomex'),
			'USER': os.getenv('DB_USER', 'postgres'),
			'PASSWORD': os.getenv('DB_PASSWORD'),
			'HOST': os.getenv('DB_HOST', 'localhost'),
			'PORT': os.getenv('DB_PORT', '5432'),
		}
	}

else:

	DATABASES = {
		'default': {
			'ENGINE': 'django.db.backends.sqlite3',
			'NAME': BASE_DIR / 'db.sqlite3',
		}
	}


# ---------------- Validacion de contrasenas ----------------

AUTH_PASSWORD_VALIDATORS = [
	{
		'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
	},
	{
		'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
	},
	{
		'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
	},
	{
		'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
	},
]


# ---------------- Autenticacion ----------------

LOGIN_URL = 'login'

LOGIN_REDIRECT_URL = 'dashboard'

LOGOUT_REDIRECT_URL = 'home'


# ---------------- Idioma y zona horaria ----------------

LANGUAGE_CODE = 'es-cl'

TIME_ZONE = 'America/Santiago'

USE_I18N = True

USE_TZ = True


# ---------------- Formato numerico ----------------

USE_THOUSAND_SEPARATOR = True

THOUSAND_SEPARATOR = '.'

NUMBER_GROUPING = 3


# ---------------- Archivos estaticos ----------------

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'


# ---------------- Archivos multimedia ----------------

MEDIA_URL = '/media/'

MEDIA_ROOT = BASE_DIR / 'media'


# ---------------- Crispy Forms ----------------

CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'

CRISPY_TEMPLATE_PACK = 'bootstrap5'


# ---------------- Correo electronico ----------------

MAILERS = {
	'default': {
		'BACKEND': 'django.core.mail.backends.console.EmailBackend',
	},
}