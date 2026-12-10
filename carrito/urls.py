
from django.urls import path
from . import views


urlpatterns = [

	# URLs para Carrito de Cotizaciones
	path('carrito/', views.ver_carrito, name='ver_carrito'),
	path('carrito/agregar/<int:id>/', views.agregar_carrito, name='agregar_carrito'),
	path('carrito/actualizar/<str:clave>/', views.actualizar_carrito, name='actualizar_carrito'),
	path('carrito/eliminar/<str:clave>/', views.eliminar_carrito, name='eliminar_carrito'),
	path('carrito/vaciar/', views.vaciar_carrito, name='vaciar_carrito'),

]
