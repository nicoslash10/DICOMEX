from django.urls import path
from . import views


urlpatterns = [

	# ---------------- Usuarios ----------------

	path(
		'administracion/usuarios/',
		views.usuario_list,
		name='admin_usuario_list'
	),

	path(
		'administracion/usuarios/registrar/',
		views.usuario_create,
		name='admin_usuario_create'
	),

	path(
		'administracion/usuarios/detalle/<int:id>/',
		views.usuario_detail,
		name='admin_usuario_detail'
	),

	path(
		'administracion/usuarios/editar/<int:id>/',
		views.usuario_update,
		name='admin_usuario_update'
	),

	path(
		'administracion/usuarios/contrasena/<int:id>/',
		views.usuario_password,
		name='admin_usuario_password'
	),

	path(
		'administracion/usuarios/estado/<int:id>/',
		views.usuario_estado,
		name='admin_usuario_estado'
	),

]