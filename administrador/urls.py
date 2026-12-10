from django.urls import path
from . import views


urlpatterns = [

	# ---------------- Panel Administrativo ----------------

	path(
		'administracion/',
		views.dashboard,
		name='dashboard'
	),


	# ---------------- Productos ----------------

	path(
		'administracion/productos/',
		views.producto_list,
		name='admin_producto_list'
	),

	path(
		'administracion/productos/registrar/',
		views.producto_create,
		name='admin_producto_create'
	),

	path(
		'administracion/productos/editar/<int:id>/',
		views.producto_update,
		name='admin_producto_update'
	),

	path(
		'administracion/productos/eliminar/<int:id>/',
		views.producto_delete,
		name='admin_producto_delete'
	),


	# ---------------- Categorias ----------------

	path(
		'administracion/categorias/',
		views.categoria_list,
		name='admin_categoria_list'
	),

	path(
		'administracion/categorias/detalle/<int:id>/',
		views.categoria_detail,
		name='admin_categoria_detail'
	),

	path(
		'administracion/categorias/registrar/',
		views.categoria_create,
		name='admin_categoria_create'
	),

	path(
		'administracion/categorias/editar/<int:id>/',
		views.categoria_update,
		name='admin_categoria_update'
	),

	path(
		'administracion/categorias/eliminar/<int:id>/',
		views.categoria_delete,
		name='admin_categoria_delete'
	),


	# ---------------- Marcas ----------------

	path(
		'administracion/marcas/',
		views.marca_list,
		name='admin_marca_list'
	),

	path(
		'administracion/marcas/detalle/<int:id>/',
		views.marca_detail,
		name='admin_marca_detail'
	),

	path(
		'administracion/marcas/registrar/',
		views.marca_create,
		name='admin_marca_create'
	),

	path(
		'administracion/marcas/editar/<int:id>/',
		views.marca_update,
		name='admin_marca_update'
	),

	path(
		'administracion/marcas/eliminar/<int:id>/',
		views.marca_delete,
		name='admin_marca_delete'
	),


	# ---------------- Fabricantes ----------------

	path(
		'administracion/fabricantes/',
		views.fabricante_list,
		name='admin_fabricante_list'
	),

	path(
		'administracion/fabricantes/detalle/<int:id>/',
		views.fabricante_detail,
		name='admin_fabricante_detail'
	),

	path(
		'administracion/fabricantes/registrar/',
		views.fabricante_create,
		name='admin_fabricante_create'
	),

	path(
		'administracion/fabricantes/editar/<int:id>/',
		views.fabricante_update,
		name='admin_fabricante_update'
	),

	path(
		'administracion/fabricantes/eliminar/<int:id>/',
		views.fabricante_delete,
		name='admin_fabricante_delete'
	),

]