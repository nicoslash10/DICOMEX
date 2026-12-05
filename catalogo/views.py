
from io import BytesIO
from xml.sax.saxutils import escape

from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.db import transaction
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.views.decorators.http import require_POST, require_GET
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils import timezone
from django.urls import reverse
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

from .models import (
    Producto,
    Categoria,
    Marca,
    Cotizacion,
    DetalleCotizacion,
)

from .forms import (
    AgregarProductoForm,
    ActualizarCarritoForm,
    ClienteForm,
    CotizacionForm,
)


# ----------------- Vista Inicio -----------------

def home(request):

    categorias = Categoria.objects.all().order_by('nombre')

    productos = Producto.objects.filter(
        destacado=True,
        visible=True
    ).select_related(
        'categoria',
        'marca',
        'fabricante',
        'inventario'
    ).order_by('id')[:4]

    contexto = {
        'categorias': categorias,
        'productos': productos,
    }

    return render(request, 'catalogo/home.html', contexto)


# ----------------- Vista Catalogo -----------------

def producto_list(request):

    query = request.GET.get('q', '').strip()
    categoria = request.GET.get('categoria', '')
    marca = request.GET.get('marca', '')
    orden = request.GET.get('orden', '')

    listado_productos = Producto.objects.filter(
        visible=True
    ).select_related(
        'categoria',
        'marca',
        'fabricante',
        'inventario'
    )

    # Buscador

    if query:

        listado_productos = listado_productos.filter(
            Q(nombre__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(marca__nombre__icontains=query) |
            Q(fabricante__nombre__icontains=query) |
            Q(categoria__nombre__icontains=query)
        )

    # Filtro por categoria

    if categoria.isdigit():

        listado_productos = listado_productos.filter(
            categoria__id=categoria
        )

    # Filtro por marca

    if marca.isdigit():

        listado_productos = listado_productos.filter(
            marca__id=marca
        )

    # Ordenar productos

    if orden == 'menor':

        listado_productos = listado_productos.order_by(
            'precio_unitario',
            'id'
        )

    elif orden == 'mayor':

        listado_productos = listado_productos.order_by(
            '-precio_unitario',
            'id'
        )

    elif orden == 'nombre':

        listado_productos = listado_productos.order_by(
            'nombre',
            'id'
        )

    else:

        listado_productos = listado_productos.order_by(
            '-destacado',
            'id'
        )

    # Total de productos

    total_productos = listado_productos.count()

    # Paginacion

    paginator = Paginator(listado_productos, 8)

    pagina = request.GET.get('page')

    productos = paginator.get_page(pagina)

    contexto = {
        'listado_productos': productos,
        'categorias': Categoria.objects.all().order_by('nombre'),
        'marcas': Marca.objects.all().order_by('nombre'),
        'query': query,
        'categoria_seleccionada': categoria,
        'marca_seleccionada': marca,
        'orden': orden,
        'total_productos': total_productos,
    }

    return render(
        request,
        'catalogo/producto/producto_list.html',
        contexto
    )


# ----------------- Detalle Producto -----------------

def producto_detail(request, id):

    producto = get_object_or_404(
        Producto.objects.select_related(
            'categoria',
            'marca',
            'fabricante',
            'inventario'
        ),
        id=id,
        visible=True
    )

    # Obtener stock del producto

    stock = obtener_stock(producto)

    # Productos relacionados

    productos_relacionados = Producto.objects.filter(
        categoria=producto.categoria,
        visible=True
    ).exclude(
        id=producto.id
    ).select_related(
        'categoria',
        'marca',
        'fabricante',
        'inventario'
    ).order_by('id')[:4]

    # Formulario para agregar al carrito

    formulario = AgregarProductoForm()

    contexto = {
        'producto': producto,
        'stock': stock,
        'productos_relacionados': productos_relacionados,
        'formulario': formulario,
    }

    return render(
        request,
        'catalogo/producto/producto_detail.html',
        contexto
    )


# ----------------- Obtener Stock -----------------

def obtener_stock(producto):

    if hasattr(producto, 'inventario'):

        return producto.inventario.stock

    return 0


# ----------------- Unidades por Presentacion -----------------

def obtener_unidades_presentacion(producto, tipo):

    if tipo == 'CAJA':

        return producto.unidades_por_caja or 0

    if tipo == 'UNIDAD':

        return 1

    return 0


# ----------------- Disponibilidad por Caja -----------------

def disponible_por_caja(producto):

    return (
        producto.precio_caja is not None
        and producto.precio_caja > 0
        and producto.unidades_por_caja is not None
        and producto.unidades_por_caja > 0
    )


# ----------------- Validar Stock del Carrito -----------------

def validar_stock_carrito(
    carrito,
    producto,
    tipo,
    cantidad
):

    unidades_presentacion = obtener_unidades_presentacion(
        producto,
        tipo
    )

    if unidades_presentacion <= 0 or cantidad <= 0:

        return False

    unidades_solicitadas = (
        cantidad * unidades_presentacion
    )

    clave_actual = f'{producto.id}_{tipo}'

    # Sumar otras presentaciones del mismo producto

    for clave, item in carrito.items():

        if (
            item['producto_id'] == producto.id
            and clave != clave_actual
        ):

            unidades_item = obtener_unidades_presentacion(
                producto,
                item['tipo_presentacion']
            )

            if unidades_item <= 0 or item['cantidad'] <= 0:

                return False

            unidades_solicitadas += (
                item['cantidad'] * unidades_item
            )

    stock = obtener_stock(producto)

    return unidades_solicitadas <= stock


# ----------------- Redireccion del Carrito -----------------

def redireccion_carrito(request, id):

    origen = request.POST.get('origen', '')

    siguiente = request.POST.get('next', '')

    # Si el producto fue agregado desde el catalogo

    if origen == 'catalogo':

        url_catalogo = reverse('producto-list')

        # Validar que la direccion pertenezca al catalogo

        if siguiente and url_has_allowed_host_and_scheme(
            url=siguiente,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure()
        ):

            if (
                siguiente == url_catalogo
                or siguiente.startswith(url_catalogo + '?')
            ):

                return redirect(siguiente)

        return redirect('producto-list')

    # Si el producto fue agregado desde su detalle

    return redirect('producto-detail', id=id)


# ----------------- Agregar Producto al Carrito -----------------

@require_POST
def agregar_carrito(request, id):

    producto = get_object_or_404(
        Producto,
        id=id,
        visible=True
    )

    formulario = AgregarProductoForm(request.POST)

    if not formulario.is_valid():

        messages.error(
            request,
            'Seleccione una presentación y cantidad válida.'
        )

        return redireccion_carrito(request, id)

    tipo = formulario.cleaned_data['tipo_presentacion']

    cantidad = formulario.cleaned_data['cantidad']

    # Validar disponibilidad de cajas

    if tipo == 'CAJA' and not disponible_por_caja(producto):

        messages.error(
            request,
            'Este producto no está disponible por caja.'
        )

        return redireccion_carrito(request, id)

    # Obtener carrito desde la sesion

    carrito = request.session.get('carrito', {})

    clave = f'{producto.id}_{tipo}'

    # Acumular cantidad si el producto ya existe

    if clave in carrito:

        cantidad += carrito[clave]['cantidad']

    # Validar stock disponible

    if not validar_stock_carrito(
        carrito,
        producto,
        tipo,
        cantidad
    ):

        messages.error(
            request,
            'La cantidad solicitada supera el stock disponible.'
        )

        return redireccion_carrito(request, id)

    # Validar precio

    try:

        precio = producto.obtener_precio(cantidad, tipo)

        if precio is None or precio <= 0:

            raise ValueError()

    except (ValueError, ValidationError):

        messages.error(
            request,
            'El producto no tiene un precio válido.'
        )

        return redireccion_carrito(request, id)

    # Guardar producto en el carrito

    carrito[clave] = {
        'producto_id': producto.id,
        'tipo_presentacion': tipo,
        'cantidad': cantidad,
    }

    request.session['carrito'] = carrito

    messages.success(
        request,
        'Producto agregado correctamente a la cotización.'
    )

    return redireccion_carrito(request, id)


# ----------------- Obtener Datos del Carrito -----------------

def obtener_datos_carrito(request):

    carrito = request.session.get('carrito', {})

    items = []

    total = 0

    total_productos = 0

    carrito_valido = True

    for clave, item in carrito.items():

        producto = Producto.objects.filter(
            id=item['producto_id'],
            visible=True
        ).select_related(
            'inventario',
            'marca'
        ).first()

        # Comprobar que el producto siga disponible

        if producto is None:

            carrito_valido = False

            items.append({
                'clave': clave,
                'producto': None,
                'cantidad': item['cantidad'],
                'disponible': False,
                'subtotal': 0,
            })

            continue

        cantidad = item['cantidad']

        tipo = item['tipo_presentacion']

        permite_caja = disponible_por_caja(producto)

        unidades = obtener_unidades_presentacion(
            producto,
            tipo
        )

        # Calcular precio actualizado

        try:

            if not unidades or unidades <= 0:

                raise ValueError()

            if tipo == 'CAJA' and not permite_caja:

                raise ValueError()

            precio = producto.obtener_precio(
                cantidad,
                tipo
            )

            if precio is None or precio <= 0:

                raise ValueError()

        except (ValueError, ValidationError):

            carrito_valido = False

            items.append({
                'clave': clave,
                'producto': producto,
                'tipo_presentacion': tipo,
                'cantidad': cantidad,
                'permite_caja': permite_caja,
                'disponible': False,
                'subtotal': 0,
                'stock': obtener_stock(producto),
            })

            continue

        # Identificar tipo de precio aplicado

        if tipo == 'CAJA':

            tipo_precio = 'Precio por caja'

        elif cantidad >= producto.cantidad_minima_mayorista:

            tipo_precio = 'Precio mayorista'

        else:

            tipo_precio = 'Precio unitario'

        # Comprobar stock actual

        disponible = validar_stock_carrito(
            carrito,
            producto,
            tipo,
            cantidad
        )

        if not disponible:

            carrito_valido = False

        # Calcular subtotal

        subtotal = precio * cantidad

        total += subtotal

        total_productos += cantidad

        items.append({
            'clave': clave,
            'producto': producto,
            'tipo_presentacion': tipo,
            'tipo_precio': tipo_precio,
            'cantidad': cantidad,
            'precio': precio,
            'permite_caja': permite_caja,
            'unidades_por_presentacion': unidades,
            'unidades_totales': cantidad * unidades,
            'subtotal': subtotal,
            'stock': obtener_stock(producto),
            'disponible': disponible,
        })

    contexto = {
        'items': items,
        'total': total,
        'total_productos': total_productos,
        'carrito_valido': carrito_valido and bool(items),
    }

    return contexto


# ----------------- Ver Carrito -----------------

def ver_carrito(request):

    contexto = obtener_datos_carrito(request)

    return render(
        request,
        'catalogo/carrito/carrito.html',
        contexto
    )


# ----------------- Actualizar Carrito -----------------

@require_POST
def actualizar_carrito(request, clave):

    carrito = request.session.get('carrito', {})

    if clave not in carrito:

        messages.error(
            request,
            'El producto no se encuentra en el carrito.'
        )

        return redirect('ver_carrito')

    # Validar formulario

    formulario = ActualizarCarritoForm(request.POST)

    if not formulario.is_valid():

        messages.error(
            request,
            'Seleccione una presentación y cantidad válida.'
        )

        return redirect('ver_carrito')

    cantidad = formulario.cleaned_data['cantidad']

    tipo = formulario.cleaned_data['tipo_presentacion']

    item = carrito[clave]

    # Obtener producto

    producto = Producto.objects.filter(
        id=item['producto_id'],
        visible=True
    ).first()

    if producto is None:

        messages.error(
            request,
            'El producto ya no está disponible.'
        )

        return redirect('ver_carrito')

    # Validar disponibilidad por caja

    if tipo == 'CAJA' and not disponible_por_caja(producto):

        messages.error(
            request,
            'Este producto no está disponible por caja.'
        )

        return redirect('ver_carrito')

    # Crear clave segun la presentacion seleccionada

    nueva_clave = f'{producto.id}_{tipo}'

    # Crear copia del carrito para realizar los cambios

    carrito_actualizado = carrito.copy()

    # Eliminar la presentacion anterior de la copia

    del carrito_actualizado[clave]

    # Acumular cantidad si la nueva presentacion ya existe

    if nueva_clave in carrito_actualizado:

        cantidad += carrito_actualizado[nueva_clave]['cantidad']

    # Validar presentacion y precio

    try:

        unidades = obtener_unidades_presentacion(
            producto,
            tipo
        )

        precio = producto.obtener_precio(
            cantidad,
            tipo
        )

        if not unidades or unidades <= 0:

            raise ValueError()

        if precio is None or precio <= 0:

            raise ValueError()

    except (ValueError, ValidationError):

        messages.error(
            request,
            'La presentación o el precio no está disponible.'
        )

        return redirect('ver_carrito')

    # Validar stock con la nueva presentacion

    if not validar_stock_carrito(
        carrito_actualizado,
        producto,
        tipo,
        cantidad
    ):

        messages.error(
            request,
            'La cantidad solicitada supera el stock disponible.'
        )

        return redirect('ver_carrito')

    # Guardar producto con la nueva presentacion

    carrito_actualizado[nueva_clave] = {
        'producto_id': producto.id,
        'tipo_presentacion': tipo,
        'cantidad': cantidad,
    }

    # Actualizar sesion despues de validar

    request.session['carrito'] = carrito_actualizado

    messages.success(
        request,
        'Producto actualizado correctamente.'
    )

    return redirect('ver_carrito')


# ----------------- Eliminar Producto -----------------

@require_POST
def eliminar_carrito(request, clave):

    carrito = request.session.get('carrito', {})

    if clave in carrito:

        del carrito[clave]

        request.session['carrito'] = carrito

        messages.success(
            request,
            'Producto eliminado de la cotización.'
        )

    return redirect('ver_carrito')


# ----------------- Vaciar Carrito -----------------

@require_POST
def vaciar_carrito(request):

    request.session['carrito'] = {}

    messages.success(
        request,
        'El carrito de cotizaciones se ha vaciado.'
    )

    return redirect('ver_carrito')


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
        'catalogo/cotizacion/cotizacion_form.html',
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
        'catalogo/cotizacion/cotizacion_detalle.html',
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
