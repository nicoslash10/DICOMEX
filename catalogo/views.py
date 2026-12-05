
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from django.urls import reverse

from .models import Producto, Categoria, Marca
from .forms import AgregarProductoForm, CantidadForm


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

            if unidades_item <= 0:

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

    if tipo == 'CAJA':

        if (
            not producto.precio_caja
            or not producto.unidades_por_caja
        ):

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

    except ValueError:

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


# ----------------- Ver Carrito -----------------

def ver_carrito(request):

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

        unidades = obtener_unidades_presentacion(
            producto,
            tipo
        )

        # Calcular precio actualizado

        try:

            if not unidades or unidades <= 0:
                raise ValueError()

            precio = producto.obtener_precio(
                cantidad,
                tipo
            )

            if precio is None or precio <= 0:
                raise ValueError()

        except ValueError:

            carrito_valido = False

            items.append({
                'clave': clave,
                'producto': producto,
                'tipo_presentacion': tipo,
                'cantidad': cantidad,
                'disponible': False,
                'subtotal': 0,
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

    return render(
        request,
        'catalogo/carrito/carrito.html',
        contexto
    )


# ----------------- Actualizar Cantidad -----------------

@require_POST
def actualizar_carrito(request, clave):

    carrito = request.session.get('carrito', {})

    if clave not in carrito:

        messages.error(
            request,
            'El producto no se encuentra en el carrito.'
        )

        return redirect('ver_carrito')

    formulario = CantidadForm(request.POST)

    if not formulario.is_valid():

        messages.error(
            request,
            'Ingrese una cantidad válida.'
        )

        return redirect('ver_carrito')

    cantidad = formulario.cleaned_data['cantidad']

    item = carrito[clave]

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

    tipo = item['tipo_presentacion']

    # Validar presentacion y precio

    try:

        unidades = obtener_unidades_presentacion(
            producto,
            tipo
        )

        precio = producto.obtener_precio(cantidad, tipo)

        if not unidades or unidades <= 0:
            raise ValueError()

        if precio is None or precio <= 0:
            raise ValueError()

    except ValueError:

        messages.error(
            request,
            'La presentación o el precio no está disponible.'
        )

        return redirect('ver_carrito')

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

        return redirect('ver_carrito')

    # Actualizar cantidad

    carrito[clave]['cantidad'] = cantidad

    request.session['carrito'] = carrito

    messages.success(
        request,
        'Cantidad actualizada correctamente.'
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
