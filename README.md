
# Proyecto DICOMEX

Sistema web de catálogo y cotización de productos para la distribuidora DICOMEX de Arica.

El sistema permite consultar productos, precios y disponibilidad de stock, generar cotizaciones en formato PDF y administrar productos e inventario mediante un panel de administración.

## Integrantes

- Nicolás Calderón
- Bruno Vidal
- Joaquín Romero

## Tecnologías utilizadas

### Backend

- Python 3.13
- Django 6.1.3
- ReportLab

### Frontend

- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Bootstrap Icons
- Notyf

### Base de datos

- PostgreSQL 19

### Herramientas de desarrollo

- Visual Studio Code
- Git y GitHub
- DBeaver
- Docker Desktop
- Docker Compose

## Funcionalidades del sistema

- Catálogo de productos.
- Búsqueda y filtrado de productos.
- Consulta de precios y disponibilidad de stock.
- Visualización del detalle de productos.
- Carrito de cotización.
- Generación de cotizaciones en formato PDF.
- Recuperación de cotizaciones.
- Inicio y cierre de sesión.
- Panel de administración.
- Gestión de productos e inventario.
- Administración de usuarios y permisos.

## Instalación mediante Docker

Docker permite ejecutar el proyecto sin instalar Python, Django ni PostgreSQL directamente en el equipo.

### 1. Requisitos previos

- Git.
- Docker Desktop.
- WSL2 para equipos con Windows que utilicen este backend.
- Visual Studio Code (opcional).

### 2. Descargar el proyecto

Clonar el repositorio de GitHub y acceder a la carpeta del proyecto.

Si el repositorio ya está clonado, actualizar la rama de desarrollo:

```bash
git checkout develop
git pull origin develop
```

### 3. Configurar las variables de entorno

Crear el archivo `.env.docker` utilizando como referencia la plantilla de configuración proporcionada por el equipo.

Configurar las credenciales de PostgreSQL, la clave secreta de Django y las variables correspondientes al entorno de desarrollo.

Por seguridad, los archivos que contienen credenciales privadas no deben publicarse en GitHub.

### 4. Construir e iniciar los contenedores

Con Docker Desktop iniciado, ejecutar:

```bash
docker compose --env-file .env.docker up -d --build
```

Este comando realiza las siguientes operaciones:

- Construye la imagen de Python.
- Instala las dependencias de requirements.txt.
- Inicia PostgreSQL 19.
- Crea el volumen persistente de la base de datos.
- Aplica las migraciones de Django.
- Inicia el servidor de desarrollo.

### 5. Verificar los contenedores

```bash
docker compose --env-file .env.docker ps
```

Los servicios web y db deben encontrarse en ejecución.

### 6. Crear un superusuario

Si la base de datos no contiene un usuario administrador, ejecutar:

```bash
docker compose --env-file .env.docker exec web python manage.py createsuperuser
```

### 7. Acceder al sistema

Abrir el navegador e ingresar a:

http://localhost:8000/

Una instalación nueva contiene la estructura de la base de datos, pero no necesariamente los productos registrados por el equipo.

Para disponer de los datos de demostración, se debe realizar una carga inicial o restaurar un respaldo autorizado.

## Comandos de Docker

### Iniciar el proyecto

```bash
docker compose --env-file .env.docker up -d
```

### Detener el proyecto

```bash
docker compose --env-file .env.docker stop
```

### Reconstruir el proyecto

```bash
docker compose --env-file .env.docker up -d --build
```

### Consultar el estado de los contenedores

```bash
docker compose --env-file .env.docker ps
```

### Consultar los registros de Django

```bash
docker compose --env-file .env.docker logs --tail=80 web
```

### Aplicar migraciones

```bash
docker compose --env-file .env.docker exec web python manage.py migrate
```

## Instalación tradicional sin Docker

Como alternativa, el proyecto puede ejecutarse mediante un entorno virtual de Python.

### Requisitos

- Python 3.13.
- Pipenv.
- PostgreSQL 19.

### 1. Crear el entorno virtual

```bash
pipenv --python 3.13
```

### 2. Instalar las dependencias

```bash
pipenv install -r requirements.txt
```

### 3. Activar el entorno virtual

```bash
pipenv shell
```

### 4. Configurar las variables de entorno

Crear el archivo `.env` utilizando como referencia `.env.example`.

Configurar una base de datos PostgreSQL local y generar una clave secreta propia.

### 5. Aplicar las migraciones

```bash
python manage.py migrate
```

### 6. Crear un superusuario

```bash
python manage.py createsuperuser
```

### 7. Ejecutar el servidor

```bash
python manage.py runserver
```

No ejecutar simultáneamente el servidor local y el servidor de Docker utilizando el mismo puerto.

## Acceso al sistema

| Sección | Dirección |
|---|---|
| Página de inicio | http://localhost:8000/ |
| Catálogo | http://localhost:8000/producto/ |
| Administración de Django | http://localhost:8000/admin/ |

## Arquitectura del entorno Docker

El entorno está compuesto por dos servicios:

| Servicio | Tecnología | Puerto externo |
|---|---|---|
| web | Python 3.13 y Django 6.1.3 | 8000 |
| db | PostgreSQL 19 | 5433 |

Django se comunica internamente con PostgreSQL mediante el nombre del servicio db y el puerto 5432.

La información de PostgreSQL se almacena en un volumen persistente, permitiendo conservar los datos después de detener o reiniciar los contenedores.

Las imágenes de productos se almacenan en el directorio media del proyecto.

## Seguridad

- Uso de variables de entorno.
- Protección de credenciales mediante .gitignore.
- Autenticación de usuarios mediante Django.
- Administración de permisos y grupos.
- Protección CSRF mediante Django.
- Validación de formularios.
- Acceso restringido a las funciones administrativas.

## Metodología de desarrollo

El proyecto utiliza la metodología Scrum, complementada con un tablero Kanban para organizar las tareas, realizar el seguimiento de actividades y gestionar los avances del equipo.

El control de versiones se realiza mediante Git y GitHub.

## Estado del proyecto

Proyecto académico desarrollado para la asignatura Proyecto Integrado de INACAP, sede Arica.

Actualmente cuenta con un entorno de desarrollo funcional mediante Docker, conexión a PostgreSQL y generación de cotizaciones en formato PDF.

El sistema se encuentra en un entorno local de desarrollo y no corresponde a un despliegue en producción.

## Institución

INACAP - Sede Arica

Ingeniería en Informática

2026
