from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST


# ---------------- Inicio de sesion ----------------

def iniciar_sesion(request):

	if request.user.is_authenticated and request.user.is_staff:
		return redirect('dashboard')

	if request.method == 'POST':

		usuario = request.POST.get('username', '').strip()
		contrasena = request.POST.get('password', '')

		user = authenticate(
			request,
			username=usuario,
			password=contrasena
		)

		if user is not None:

			if user.is_staff:

				login(request, user)

				messages.success(
					request,
					'Bienvenido al panel de administracion.'
				)

				return redirect('dashboard')

			else:

				messages.error(
					request,
					'No tiene permisos para ingresar al panel.'
				)

		else:

			messages.error(
				request,
				'Usuario o contraseña incorrectos.'
			)

	return render(
		request,
		'autenticacion/login.html'
	)


# ---------------- Cierre de sesion ----------------

@login_required
@require_POST
def cerrar_sesion(request):

	logout(request)

	messages.success(
		request,
		'Sesion cerrada correctamente.'
	)

	return redirect('home')