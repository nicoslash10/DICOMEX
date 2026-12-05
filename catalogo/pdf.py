
from io import BytesIO
from xml.sax.saxutils import escape

from django.utils import timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


# ----------------- Formato Moneda Chilena -----------------

def formato_clp(valor):

    return f'${valor:,}'.replace(',', '.')


# ----------------- Generar PDF Cotizacion -----------------

def generar_pdf_cotizacion(cotizacion):

    # Crear documento en memoria

    buffer = BytesIO()

    documento = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    # Colores corporativos

    azul = colors.HexColor('#1600E8')
    amarillo = colors.HexColor('#FFD600')
    gris = colors.HexColor('#F3F4F6')

    # Estilos del documento

    estilos = getSampleStyleSheet()

    estilos['Title'].textColor = azul

    estilos['Heading2'].textColor = azul

    # Elementos del PDF

    elementos = []

    # Encabezado

    elementos.append(
        Paragraph('DICOMEX', estilos['Title'])
    )

    elementos.append(
        Paragraph(
            'Distribuidora de confitería y snacks',
            estilos['Normal']
        )
    )

    elementos.append(
        Paragraph('Arica, Chile', estilos['Normal'])
    )

    elementos.append(Spacer(1, 15))

    # Titulo

    elementos.append(
        Paragraph('COTIZACIÓN', estilos['Heading2'])
    )

    # Fecha de emision

    fecha = cotizacion.fecha

    if timezone.is_aware(fecha):

        fecha = timezone.localtime(fecha)

    fecha = fecha.strftime('%d/%m/%Y %H:%M')

    elementos.append(
        Paragraph(
            f'<b>Código:</b> {cotizacion.codigo}',
            estilos['Normal']
        )
    )

    elementos.append(
        Paragraph(
            f'<b>Fecha:</b> {fecha}',
            estilos['Normal']
        )
    )

    elementos.append(Spacer(1, 15))

    # Datos del cliente

    cliente = cotizacion.cliente

    elementos.append(
        Paragraph('Datos del cliente', estilos['Heading2'])
    )

    elementos.append(
        Paragraph(
            f'<b>Nombre:</b> {escape(cliente.nombre)}',
            estilos['Normal']
        )
    )

    elementos.append(
        Paragraph(
            f'<b>Correo:</b> {escape(cliente.correo)}',
            estilos['Normal']
        )
    )

    telefono = cliente.telefono or 'No informado'

    elementos.append(
        Paragraph(
            f'<b>Teléfono:</b> {escape(telefono)}',
            estilos['Normal']
        )
    )

    elementos.append(Spacer(1, 15))

    # Productos cotizados

    elementos.append(
        Paragraph(
            'Productos cotizados',
            estilos['Heading2']
        )
    )

    datos = [
        [
            'Producto',
            'Presentación',
            'Cant.',
            'Total un.',
            'Precio',
            'Subtotal',
        ]
    ]

    detalles = cotizacion.detalles.select_related(
        'producto'
    ).order_by('id')

    total = 0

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

        datos.append([
            Paragraph(
                escape(detalle.producto.nombre),
                estilos['Normal']
            ),
            Paragraph(
                presentacion,
                estilos['Normal']
            ),
            str(detalle.cantidad),
            str(unidades_totales),
            formato_clp(detalle.precio_aplicado),
            formato_clp(detalle.subtotal),
        ])

        total += detalle.subtotal

    # Crear tabla de productos

    tabla = Table(
        datos,
        colWidths=[130, 90, 40, 50, 85, 100],
        repeatRows=1
    )

    tabla.setStyle(
        TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), azul),

            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),

            ('FONTSIZE', (0, 0), (-1, -1), 9),

            ('ALIGN', (2, 1), (3, -1), 'CENTER'),

            ('ALIGN', (4, 1), (-1, -1), 'RIGHT'),

            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

            ('TOPPADDING', (0, 0), (-1, -1), 8),

            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),

            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
                colors.white,
                gris
            ]),

            ('LINEBELOW', (0, 0), (-1, 0), 2, amarillo),

            ('GRID', (0, 1), (-1, -1), 0.4, colors.lightgrey),
        ])
    )

    elementos.append(tabla)

    elementos.append(Spacer(1, 15))

    # Total de la cotizacion

    elementos.append(
        Paragraph(
            f'TOTAL COTIZACIÓN: {formato_clp(total)}',
            estilos['Heading2']
        )
    )

    elementos.append(Spacer(1, 15))

    # Observaciones

    elementos.append(
        Paragraph('Observaciones', estilos['Heading2'])
    )

    observacion = (
        cotizacion.observacion or 'Sin observaciones.'
    )

    observacion = escape(observacion).replace('\n', '<br/>')

    elementos.append(
        Paragraph(
            observacion,
            estilos['Normal']
        )
    )

    elementos.append(Spacer(1, 20))

    # Aviso informativo

    elementos.append(
        Paragraph(
            '<b>Importante:</b> Esta cotización es de carácter '
            'informativo y está sujeta a disponibilidad y '
            'precios vigentes. No constituye una compra '
            'ni una reserva de inventario.',
            estilos['Normal']
        )
    )

    # Generar PDF

    documento.build(elementos)

    buffer.seek(0)

    return buffer
