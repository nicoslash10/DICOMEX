from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.db import transaction

from .forms import (
	UsuarioForm,
	UsuarioEditarForm,
	UsuarioPasswordForm
)


Usuario = get_user_model()


# ---------------- Verificar acceso ----------------

def verificar_acceso(request):

	if not request.user.is_superuser:

		raise PermissionDenied


# ---------------- Proteger usuarios ----------------

def verificar_usuario(request, usuario):

	if usuario.is_superuser:

		raise PermissionDenied

	if usuario.id == request.user.id:

		raise PermissionDenied


# ---------------- Listado de usuarios ----------------

@login_required
def usuario_list(request):

	verificar_acceso(request)

	query = request.GET.get('q', '').strip()

	estado = request.GET.get('estado', '')

	grupo = request.GET.get('grupo', '')

	usuarios = Usuario.objects.prefetch_related(
		'groups'
	).order_by('username', 'id')


	# Buscar por nombre o correo

	if query:

		usuarios = usuarios.filter(

			Q(username__icontains=query) |
			Q(email__icontains=query) |
			Q(first_name__icontains=query) |
			Q(last_name__icontains=query)

		)


	# Filtrar por estado

	if estado == 'activo':

		usuarios = usuarios.filter(is_active=True)

	elif estado == 'inactivo':

		usuarios = usuarios.filter(is_active=False)


	# Filtrar por tipo de cuenta

	if grupo == 'superusuario':

		usuarios = usuarios.filter(is_superuser=True)

	elif grupo == 'administrador':

		usuarios = usuarios.filter(
			groups__name='Administrador',
			is_superuser=False
		)

	elif grupo == 'inventario':

		usuarios = usuarios.filter(
			groups__name='Encargado de inventario',
			is_superuser=False
		)


	usuarios = usuarios.distinct()

	total_usuarios = usuarios.count()


	# Resumen de usuarios

	total_activos = Usuario.objects.filter(
		is_active=True
	).count()

	total_inactivos = Usuario.objects.filter(
		is_active=False
	).count()

	total_superusuarios = Usuario.objects.filter(
		is_superuser=True
	).count()


	# Paginacion

	paginador = Paginator(usuarios, 10)

	pagina = request.GET.get('page')

	listado_usuarios = paginador.get_page(pagina)


	contexto = {

		'listado_usuarios': listado_usuarios,

		'total_usuarios': total_usuarios,

		'total_activos': total_activos,

		'total_inactivos': total_inactivos,

		'total_superusuarios': total_superusuarios,

		'query': query,

		'estado_seleccionado': estado,

		'grupo_seleccionado': grupo

	}

	return render(
		request,
		'usuarios/usuario_list.html',
		contexto
	)


# ---------------- Registrar usuario ----------------

@login_required
def usuario_create(request):

	verificar_acceso(request)

	if request.method == 'POST':

		formulario = UsuarioForm(request.POST)

		if formulario.is_valid():

			with transaction.atomic():

				usuario = formulario.save(commit=False)

				grupo = formulario.cleaned_data['grupo']

				usuario.is_staff = True

				usuario.is_active = True


				# Determinar tipo de cuenta

				if grupo == 'superusuario':

					usuario.is_superuser = True

				else:

					usuario.is_superuser = False


				# Guardar usuario

				usuario.save()


				# Asignar grupo si no es superusuario

				if not usuario.is_superuser:

					usuario.groups.set([grupo])


			# Mensaje segun tipo de cuenta

			if usuario.is_superuser:

				messages.success(
					request,
					'Superusuario registrado correctamente.'
				)

			else:

				messages.success(
					request,
					'Usuario registrado correctamente.'
				)


			return redirect('admin_usuario_list')

		else:

			messages.error(
				request,
				'Revise los datos ingresados en el formulario.'
			)

	else:

		formulario = UsuarioForm()


	contexto = {

		'formulario': formulario,

		'titulo': 'Crear usuario',

		'texto_boton': 'Crear usuario',

		'usuario': None

	}

	return render(
		request,
		'usuarios/usuario_form.html',
		contexto
	)


# ---------------- Detalle de usuario ----------------

@login_required
def usuario_detail(request, id):

	verificar_acceso(request)

	usuario = get_object_or_404(
		Usuario,
		id=id
	)

	grupos = usuario.groups.all().order_by('name')

	permisos_directos = usuario.user_permissions.all()


	# Determinar tipo de cuenta

	if usuario.is_superuser:

		tipo_cuenta = 'Superusuario'

	elif grupos.exists():

		tipo_cuenta = ', '.join(
			grupos.values_list('name', flat=True)
		)

	else:

		tipo_cuenta = 'Sin grupo asignado'


	# Obtener permisos del usuario

	permisos = sorted(usuario.get_all_permissions())

	total_permisos = len(permisos)


	contexto = {

		'usuario': usuario,

		'grupos': grupos,

		'tipo_cuenta': tipo_cuenta,

		'permisos': permisos,

		'permisos_directos': permisos_directos,

		'total_permisos': total_permisos

	}

	return render(
		request,
		'usuarios/usuario_detail.html',
		contexto
	)


# ---------------- Editar usuario ----------------

@login_required
def usuario_update(request, id):

	verificar_acceso(request)

	usuario = get_object_or_404(
		Usuario,
		id=id
	)

	verificar_usuario(request, usuario)


	if request.method == 'POST':

		formulario = UsuarioEditarForm(
			request.POST,
			instance=usuario
		)

		if formulario.is_valid():

			with transaction.atomic():

				usuario = formulario.save(commit=False)

				usuario.is_staff = True

				usuario.is_superuser = False

				usuario.save()


				# Actualizar grupo

				grupo = formulario.cleaned_data['grupo']

				usuario.groups.set([grupo])


				# Evitar conservar permisos directos
				# que no correspondan al nuevo rol

				usuario.user_permissions.clear()


			messages.success(
				request,
				'Usuario actualizado correctamente.'
			)

			return redirect('admin_usuario_list')

		else:

			messages.error(
				request,
				'Revise los datos ingresados en el formulario.'
			)

	else:

		formulario = UsuarioEditarForm(
			instance=usuario
		)


	contexto = {

		'formulario': formulario,

		'titulo': 'Editar usuario',

		'texto_boton': 'Guardar cambios',

		'usuario': usuario

	}

	return render(
		request,
		'usuarios/usuario_form.html',
		contexto
	)


# ---------------- Cambiar contrasena ----------------

@login_required
def usuario_password(request, id):

	verificar_acceso(request)

	usuario = get_object_or_404(
		Usuario,
		id=id
	)

	verificar_usuario(request, usuario)


	if request.method == 'POST':

		formulario = UsuarioPasswordForm(
			usuario,
			request.POST
		)

		if formulario.is_valid():

			formulario.save()

			messages.success(
				request,
				'Contraseña actualizada correctamente.'
			)

			return redirect(
				'admin_usuario_detail',
				id=usuario.id
			)

		else:

			messages.error(
				request,
				'Revise los requisitos de la contraseña.'
			)

	else:

		formulario = UsuarioPasswordForm(usuario)


	contexto = {

		'formulario': formulario,

		'usuario': usuario,

		'titulo': 'Cambiar contraseña'

	}

	return render(
		request,
		'usuarios/usuario_password.html',
		contexto
	)


# ---------------- Activar o desactivar usuario ----------------

@login_required
def usuario_estado(request, id):

	verificar_acceso(request)

	usuario = get_object_or_404(
		Usuario,
		id=id
	)

	verificar_usuario(request, usuario)


	if request.method == 'POST':

		accion = request.POST.get('accion', '')

		if accion == 'desactivar':

			usuario.is_active = False

			usuario.save(update_fields=['is_active'])

			messages.success(
				request,
				'Usuario desactivado correctamente.'
			)

		elif accion == 'activar':

			usuario.is_active = True

			usuario.save(update_fields=['is_active'])

			messages.success(
				request,
				'Usuario activado correctamente.'
			)

		else:

			messages.error(
				request,
				'La acción solicitada no es válida.'
			)

		return redirect('admin_usuario_list')


	if usuario.is_active:

		titulo = 'Desactivar usuario'

		accion = 'desactivar'

		texto_boton = 'Desactivar usuario'

	else:

		titulo = 'Activar usuario'

		accion = 'activar'

		texto_boton = 'Activar usuario'


	contexto = {

		'usuario': usuario,

		'titulo': titulo,

		'accion': accion,

		'texto_boton': texto_boton

	}

	return render(
		request,
		'usuarios/usuario_confirm_estado.html',
		contexto
	)