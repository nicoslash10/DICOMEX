from django.shortcuts import render, get_object_or_404
from .models import Producto, Categoria, Marca
from django.db.models import Q
from django.core.paginator import Paginator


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

    stock = 0

    if hasattr(producto, 'inventario'):
        stock = producto.inventario.stock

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

    contexto = {
        'producto': producto,
        'stock': stock,
        'productos_relacionados': productos_relacionados,
    }

    return render(
        request,
        'catalogo/producto/producto_detail.html',
        contexto
    )
