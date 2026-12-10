from django.urls import path
from . import views


urlpatterns = [

	# URLs para Autenticacion

	path('login/', views.iniciar_sesion, name='login'),

	path('logout/', views.cerrar_sesion, name='cerrar_sesion'),

]