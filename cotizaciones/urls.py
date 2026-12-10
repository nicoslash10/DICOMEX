from django.urls import path
from . import views


urlpatterns = [

	# Generar cotizacion
	path(
		'cotizacion/generar/',
		views.generar_cotizacion,
		name='generar_cotizacion'
	),

	# Detalle cotizacion
	path(
		'cotizacion/<uuid:codigo>/',
		views.cotizacion_detalle,
		name='cotizacion_detalle'
	),

	# Descargar cotizacion PDF
	path(
		'cotizacion/<uuid:codigo>/pdf/',
		views.descargar_cotizacion_pdf,
		name='descargar_cotizacion_pdf'
	),

]