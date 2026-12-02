from django.urls import path
from . import views


urlpatterns = [
    # URLs para Inicio
    path('', views.home, name='home'),

    # URLs para Producto
    path('producto/', views.producto_list, name='producto-list'),
]