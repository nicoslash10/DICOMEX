
# Proyecto DICOMEX

Sistema web de catálogo y cotización de productos para la distribuidora DICOMEX de Arica.

## Integrantes

- Nicolás Calderón
- Bruno Vidal
- Joaquín Romero

## Tecnologías utilizadas

- Python 3.13
- Django
- Bootstrap 5
- Bootstrap Icons
- HTML
- CSS
- SQLite (desarrollo)
- PostgreSQL (implementación posterior)
- Git y GitHub

## Instalación del proyecto

1. Crear el entorno virtual:

    pipenv --python 3.13

2. Instalar las dependencias:

    pipenv install -r requirements.txt

3. Activar el entorno virtual:

    pipenv shell

4. Crear el archivo .env utilizando como referencia
   el archivo .env.example y generar una clave secreta propia.

5. Aplicar las migraciones:

    python manage.py migrate

6. Crear un superusuario:

    python manage.py createsuperuser

7. Ejecutar el servidor:

    python manage.py runserver

## Acceso al sistema

- Inicio: http://127.0.0.1:8000/
- Catálogo: http://127.0.0.1:8000/producto/
- Administración: http://127.0.0.1:8000/admin/

## Metodología de desarrollo

Scrum con tablero Kanban y control de versiones
mediante Git y GitHub.

## Estado del proyecto

Proyecto en desarrollo para la asignatura
Proyecto Integrado de INACAP, sede Arica.
