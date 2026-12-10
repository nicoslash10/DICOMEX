from django.urls import path
from . import views


urlpatterns = [

	# Inicio
	path(
		'',
		views.home,
		name='home'
	),

	# Listado de productos
	path(
		'producto/',
		views.producto_list,
		name='producto-list'
	),

	# Detalle del producto
	path(
		'producto/<int:id>/',
		views.producto_detail,
		name='producto-detail'
	),

]
