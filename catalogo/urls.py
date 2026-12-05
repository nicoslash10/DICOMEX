
from django.urls import path
from . import views


urlpatterns = [

    # URLs para Inicio

    path('', views.home, name='home'),

    # URLs para Producto

    path('producto/', views.producto_list, name='producto-list'),

    path('producto/<int:id>/', views.producto_detail, name='producto-detail'),

    # URLs para Carrito de Cotizaciones

    path('carrito/', views.ver_carrito, name='ver_carrito'),

    path('carrito/agregar/<int:id>/', views.agregar_carrito, name='agregar_carrito'),

    path('carrito/actualizar/<str:clave>/', views.actualizar_carrito, name='actualizar_carrito'),

    path('carrito/eliminar/<str:clave>/', views.eliminar_carrito, name='eliminar_carrito'),

    path('carrito/vaciar/', views.vaciar_carrito, name='vaciar_carrito'),

    # URLs para Cotizaciones

    path('cotizacion/generar/', views.generar_cotizacion, name='generar_cotizacion'),

    path('cotizacion/<uuid:codigo>/', views.cotizacion_detalle, name='cotizacion_detalle'),

    # URL para Descargar Cotizacion PDF

    path('cotizacion/<uuid:codigo>/pdf/', views.descargar_cotizacion_pdf, name='descargar_cotizacion_pdf'),

]

