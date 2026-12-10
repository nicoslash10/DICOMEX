
from io import BytesIO
from xml.sax.saxutils import escape

from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction
from django.contrib import messages
from django.views.decorators.http import require_GET
from django.utils import timezone
from django.http import FileResponse

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.platypus import (
	SimpleDocTemplate,
	Paragraph,
	Spacer,
	Table,
	TableStyle,
)

from catalogo.models import (
	Cotizacion,
	DetalleCotizacion,
)

from carrito.views import obtener_datos_carrito

from .forms import (
	ClienteForm,
	CotizacionForm,
)


# ----------------- Generar Cotizacion -----------------

def generar_cotizacion(request):

	contexto = obtener_datos_carrito(request)

	# Validar que el carrito tenga productos disponibles

	if not contexto['carrito_valido']:

		messages.error(
			request,
			'Revise los productos de su carrito antes de cotizar.'
		)

		return redirect('ver_carrito')

	if request.method == 'POST':

		formulario_cliente = ClienteForm(request.POST)

		formulario_cotizacion = CotizacionForm(request.POST)

		if (
			formulario_cliente.is_valid()
			and formulario_cotizacion.is_valid()
		):

			# Guardar todos los registros en una transaccion

			with transaction.atomic():

				# Guardar datos del cliente

				cliente = formulario_cliente.save()

				# Crear cotizacion

				cotizacion = Cotizacion.objects.create(
					cliente=cliente,
					observacion=formulario_cotizacion.cleaned_data[
						'observacion'
					]
				)

				# Guardar productos de la cotizacion

				for item in contexto['items']:

					DetalleCotizacion.objects.create(
						cotizacion=cotizacion,
						producto=item['producto'],
						tipo_presentacion=item['tipo_presentacion'],
						cantidad=item['cantidad'],
						precio_aplicado=item['precio'],
						unidades_por_presentacion=item[
							'unidades_por_presentacion'
						]
					)

			# Autorizar consulta desde la sesion actual

			cotizaciones_autorizadas = request.session.get(
				'cotizaciones_autorizadas',
				[]
			)

			cotizaciones_autorizadas.append(
				str(cotizacion.codigo)
			)

			request.session['cotizaciones_autorizadas'] = (
				cotizaciones_autorizadas
			)

			# Vaciar carrito despues de guardar

			request.session['carrito'] = {}

			messages.success(
				request,
				'Cotización generada correctamente.'
			)

			return redirect(
				'cotizacion_detalle',
				codigo=cotizacion.codigo
			)

	else:

		formulario_cliente = ClienteForm()

		formulario_cotizacion = CotizacionForm()

	contexto['formulario_cliente'] = formulario_cliente

	contexto['formulario_cotizacion'] = formulario_cotizacion

	return render(
		request,
		'cotizaciones/cotizacion_form.html',
		contexto
	)


# ----------------- Detalle Cotizacion -----------------

def cotizacion_detalle(request, codigo):

	# Comprobar autorizacion de la sesion

	cotizaciones_autorizadas = request.session.get(
		'cotizaciones_autorizadas',
		[]
	)

	if str(codigo) not in cotizaciones_autorizadas:

		messages.error(
			request,
			'No tiene acceso a esta cotización.'
		)

		return redirect('home')

	# Obtener cotizacion registrada

	cotizacion = get_object_or_404(
		Cotizacion,
		codigo=codigo
	)

	# Obtener productos cotizados

	detalles = cotizacion.detalles.select_related(
		'producto'
	).all()

	contexto = {
		'cotizacion': cotizacion,
		'detalles': detalles,
		'cliente': cotizacion.cliente,
		'total': cotizacion.total,
	}

	return render(
		request,
		'cotizaciones/cotizacion_detalle.html',
		contexto
	)


# ----------------- Formato Moneda Chilena -----------------

def formato_clp(valor):

	return f'${valor:,.0f}'.replace(',', '.')


# ----------------- Pie de Pagina PDF -----------------

def pie_pagina_pdf(canvas, documento):

	canvas.saveState()

	ancho, alto = A4

	canvas.setStrokeColor(
		colors.HexColor('#FFD600')
	)

	canvas.setLineWidth(2)

	canvas.line(
		36,
		45,
		ancho - 36,
		45
	)

	canvas.setFont('Helvetica', 8)

	canvas.setFillColor(
		colors.HexColor('#666666')
	)

	canvas.drawString(
		36,
		30,
		'DICOMEX | Arica, Chile'
	)

	canvas.drawRightString(
		ancho - 36,
		30,
		f'Página {documento.page}'
	)

	canvas.restoreState()


# ----------------- Descargar Cotizacion PDF -----------------

@require_GET
def descargar_cotizacion_pdf(request, codigo):

	# Comprobar autorizacion de la sesion

	cotizaciones_autorizadas = request.session.get(
		'cotizaciones_autorizadas',
		[]
	)

	if str(codigo) not in cotizaciones_autorizadas:

		messages.error(
			request,
			'No tiene autorización para descargar esta cotización.'
		)

		return redirect('home')

	# Obtener cotizacion y cliente

	cotizacion = get_object_or_404(
		Cotizacion.objects.select_related('cliente'),
		codigo=codigo
	)

	cliente = cotizacion.cliente

	detalles = list(
		cotizacion.detalles.select_related(
			'producto'
		).order_by('id')
	)

	total = sum(
		detalle.subtotal for detalle in detalles
	)

	# Crear archivo PDF en memoria

	buffer = BytesIO()

	documento = SimpleDocTemplate(
		buffer,
		pagesize=A4,
		rightMargin=36,
		leftMargin=36,
		topMargin=36,
		bottomMargin=60,
		title=f'Cotización DICOMEX {cotizacion.codigo}',
		author='DICOMEX'
	)

	# Colores corporativos

	azul = colors.HexColor('#1600E8')

	amarillo = colors.HexColor('#FFD600')

	gris = colors.HexColor('#F3F4F6')

	gris_oscuro = colors.HexColor('#666666')

	# Estilos del documento

	estilos = getSampleStyleSheet()

	estilos.add(
		ParagraphStyle(
			name='MarcaDicomex',
			fontName='Helvetica-Bold',
			fontSize=24,
			leading=28,
			textColor=colors.white
		)
	)

	estilos.add(
		ParagraphStyle(
			name='EncabezadoDicomex',
			fontName='Helvetica',
			fontSize=10,
			leading=14,
			textColor=colors.white
		)
	)

	estilos.add(
		ParagraphStyle(
			name='TituloCotizacion',
			fontName='Helvetica-Bold',
			fontSize=20,
			leading=24,
			textColor=azul
		)
	)

	estilos.add(
		ParagraphStyle(
			name='DatosCotizacion',
			fontName='Helvetica',
			fontSize=10,
			leading=15,
			spaceAfter=4
		)
	)

	estilos.add(
		ParagraphStyle(
			name='CeldaProducto',
			fontName='Helvetica',
			fontSize=9,
			leading=12,
			splitLongWords=True
		)
	)

	estilos.add(
		ParagraphStyle(
			name='CeldaCentrada',
			fontName='Helvetica',
			fontSize=9,
			leading=12,
			alignment=TA_CENTER
		)
	)

	estilos.add(
		ParagraphStyle(
			name='CeldaPrecio',
			fontName='Helvetica',
			fontSize=9,
			leading=12,
			alignment=TA_RIGHT
		)
	)

	estilos.add(
		ParagraphStyle(
			name='CabeceraTabla',
			fontName='Helvetica-Bold',
			fontSize=8,
			leading=11,
			alignment=TA_CENTER,
			textColor=colors.white
		)
	)

	estilos.add(
		ParagraphStyle(
			name='TotalCotizacion',
			fontName='Helvetica-Bold',
			fontSize=15,
			leading=19,
			alignment=TA_RIGHT,
			textColor=azul
		)
	)

	estilos.add(
		ParagraphStyle(
			name='NotaInformativa',
			fontName='Helvetica',
			fontSize=9,
			leading=13,
			textColor=gris_oscuro
		)
	)

	# Lista de elementos del documento

	elementos = []

	# Encabezado corporativo

	encabezado = Table(
		[
			[
				Paragraph(
					'DICOMEX',
					estilos['MarcaDicomex']
				)
			],
			[
				Paragraph(
					'Distribuidora de confitería y snacks',
					estilos['EncabezadoDicomex']
				)
			],
			[
				Paragraph(
					'Arica, Chile',
					estilos['EncabezadoDicomex']
				)
			],
		],
		colWidths=[documento.width]
	)

	encabezado.setStyle(
		TableStyle([
			('BACKGROUND', (0, 0), (-1, -1), azul),
			('LEFTPADDING', (0, 0), (-1, -1), 15),
			('RIGHTPADDING', (0, 0), (-1, -1), 15),
			('TOPPADDING', (0, 0), (-1, 0), 14),
			('BOTTOMPADDING', (0, -1), (-1, -1), 14),
			('LINEBELOW', (0, -1), (-1, -1), 4, amarillo),
		])
	)

	elementos.append(encabezado)

	elementos.append(Spacer(1, 22))

	elementos.append(
		Paragraph(
			'COTIZACIÓN',
			estilos['TituloCotizacion']
		)
	)

	elementos.append(Spacer(1, 12))

	# Fecha de emision

	fecha = cotizacion.fecha

	if timezone.is_aware(fecha):

		fecha = timezone.localtime(fecha)

	fecha_formateada = fecha.strftime(
		'%d/%m/%Y %H:%M'
	)

	# Informacion de la cotizacion

	elementos.append(
		Paragraph(
			f'<b>Código:</b> {cotizacion.codigo}',
			estilos['DatosCotizacion']
		)
	)

	elementos.append(
		Paragraph(
			f'<b>Fecha de emisión:</b> {fecha_formateada}',
			estilos['DatosCotizacion']
		)
	)

	elementos.append(Spacer(1, 12))

	# Datos del cliente

	elementos.append(
		Paragraph(
			'Datos del cliente',
			estilos['Heading2']
		)
	)

	elementos.append(
		Paragraph(
			f'<b>Nombre:</b> {escape(cliente.nombre)}',
			estilos['DatosCotizacion']
		)
	)

	elementos.append(
		Paragraph(
			f'<b>Correo:</b> {escape(cliente.correo)}',
			estilos['DatosCotizacion']
		)
	)

	telefono = cliente.telefono or 'No informado'

	elementos.append(
		Paragraph(
			f'<b>Teléfono:</b> {escape(telefono)}',
			estilos['DatosCotizacion']
		)
	)

	elementos.append(Spacer(1, 15))

	# Detalle de productos

	elementos.append(
		Paragraph(
			'Productos cotizados',
			estilos['Heading2']
		)
	)

	datos_tabla = [
		[
			Paragraph(
				'Producto',
				estilos['CabeceraTabla']
			),
			Paragraph(
				'Presentación',
				estilos['CabeceraTabla']
			),
			Paragraph(
				'Cant.',
				estilos['CabeceraTabla']
			),
			Paragraph(
				'Total un.',
				estilos['CabeceraTabla']
			),
			Paragraph(
				'Precio',
				estilos['CabeceraTabla']
			),
			Paragraph(
				'Subtotal',
				estilos['CabeceraTabla']
			),
		]
	]

	# Agregar productos registrados en la cotizacion

	for detalle in detalles:

		if detalle.tipo_presentacion == 'CAJA':

			presentacion = (
				f'Caja ({detalle.unidades_por_presentacion} un.)'
			)

		else:

			presentacion = 'Unidad'

		unidades_totales = (
			detalle.cantidad *
			detalle.unidades_por_presentacion
		)

		datos_tabla.append([
			Paragraph(
				escape(detalle.producto.nombre),
				estilos['CeldaProducto']
			),
			Paragraph(
				presentacion,
				estilos['CeldaCentrada']
			),
			Paragraph(
				str(detalle.cantidad),
				estilos['CeldaCentrada']
			),
			Paragraph(
				str(unidades_totales),
				estilos['CeldaCentrada']
			),
			Paragraph(
				formato_clp(detalle.precio_aplicado),
				estilos['CeldaPrecio']
			),
			Paragraph(
				formato_clp(detalle.subtotal),
				estilos['CeldaPrecio']
			),
		])

	# Crear tabla de productos

	tabla_productos = Table(
		datos_tabla,
		colWidths=[
			documento.width * 0.30,
			documento.width * 0.19,
			documento.width * 0.09,
			documento.width * 0.10,
			documento.width * 0.15,
			documento.width * 0.17,
		],
		repeatRows=1,
		hAlign='LEFT'
	)

	tabla_productos.setStyle(
		TableStyle([
			('BACKGROUND', (0, 0), (-1, 0), azul),
			('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
			('ROWBACKGROUNDS', (0, 1), (-1, -1), [
				colors.white,
				gris
			]),
			('LINEBELOW', (0, 0), (-1, 0), 2, amarillo),
			('LINEBELOW', (0, 1), (-1, -1), 0.4, colors.lightgrey),
			('TOPPADDING', (0, 0), (-1, -1), 9),
			('BOTTOMPADDING', (0, 0), (-1, -1), 9),
		])
	)

	elementos.append(tabla_productos)

	elementos.append(Spacer(1, 18))

	# Total de la cotizacion

	tabla_total = Table(
		[
			[
				Paragraph(
					'<b>TOTAL COTIZACIÓN</b>',
					estilos['DatosCotizacion']
				),
				Paragraph(
					formato_clp(total),
					estilos['TotalCotizacion']
				),
			]
		],
		colWidths=[
			documento.width * 0.60,
			documento.width * 0.40,
		]
	)

	tabla_total.setStyle(
		TableStyle([
			('BACKGROUND', (0, 0), (-1, -1), gris),
			('LINEABOVE', (0, 0), (-1, 0), 3, amarillo),
			('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
			('TOPPADDING', (0, 0), (-1, -1), 12),
			('BOTTOMPADDING', (0, 0), (-1, -1), 12),
		])
	)

	elementos.append(tabla_total)

	elementos.append(Spacer(1, 18))

	# Observaciones del cliente

	elementos.append(
		Paragraph(
			'Observaciones',
			estilos['Heading2']
		)
	)

	observacion = (
		cotizacion.observacion or 'Sin observaciones.'
	)

	observacion = escape(observacion).replace(
		'\n',
		'<br/>'
	)

	elementos.append(
		Paragraph(
			observacion,
			estilos['DatosCotizacion']
		)
	)

	elementos.append(Spacer(1, 18))

	# Informacion importante

	elementos.append(
		Paragraph(
			'<b>Información importante</b>',
			estilos['DatosCotizacion']
		)
	)

	elementos.append(
		Paragraph(
			'La presente cotización es de carácter informativo '
			'y está sujeta a la disponibilidad de los productos '
			'y a los precios vigentes. Este documento no '
			'constituye una compra ni una reserva de inventario.',
			estilos['NotaInformativa']
		)
	)

	# Generar documento PDF

	documento.build(
		elementos,
		onFirstPage=pie_pagina_pdf,
		onLaterPages=pie_pagina_pdf
	)

	# Regresar al inicio del archivo

	buffer.seek(0)

	# Nombre del archivo descargado

	nombre_archivo = (
		f'Cotizacion_DICOMEX_{cotizacion.codigo}.pdf'
	)

	# Descargar PDF

	respuesta = FileResponse(
		buffer,
		as_attachment=True,
		filename=nombre_archivo,
		content_type='application/pdf'
	)

	respuesta['Cache-Control'] = 'private, no-store'

	return respuesta
