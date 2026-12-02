from django.shortcuts import render
from .models import Producto, Categoria, Marca
from django.db.models import Q
from django.core.paginator import Paginator


# ----------------- Vista Inicio -----------------

def home(request):
    categorias = Categoria.objects.all()
    productos = Producto.objects.filter(destacado=True, visible=True)[:4]

    contexto = {
        'categorias': categorias,
        'productos': productos,
    }

    return render(request, 'catalogo/home.html', contexto)


# ----------------- Vista Catalogo -----------------

def producto_list(request):
    query = request.GET.get('q', '')
    categoria = request.GET.get('categoria', '')
    marca = request.GET.get('marca', '')
    orden = request.GET.get('orden', '')

    listado_productos = Producto.objects.filter(visible=True).order_by('id')

    # Buscador
    if query:
        listado_productos = listado_productos.filter(
            Q(nombre__icontains=query) | Q(descripcion__icontains=query)
        )

    # Filtro por categoria
    if categoria.isdigit():
        listado_productos = listado_productos.filter(categoria__id=categoria)

    # Filtro por marca
    if marca.isdigit():
        listado_productos = listado_productos.filter(marca__id=marca)

    # Ordenar productos
    if orden == 'menor':
        listado_productos = listado_productos.order_by('precio_unitario')
    elif orden == 'mayor':
        listado_productos = listado_productos.order_by('-precio_unitario')
    elif orden == 'nombre':
        listado_productos = listado_productos.order_by('nombre')
    else:
        listado_productos = listado_productos.order_by('-destacado', 'id')

    total_productos = listado_productos.count()

    # Paginacion
    paginator = Paginator(listado_productos, 8)
    pagina = request.GET.get('page')
    productos = paginator.get_page(pagina)

    contexto = {
        'listado_productos': productos,
        'categorias': Categoria.objects.all(),
        'marcas': Marca.objects.all(),
        'query': query,
        'categoria_seleccionada': categoria,
        'marca_seleccionada': marca,
        'orden': orden,
        'total_productos': total_productos,
    }

    return render(request, 'catalogo/producto/producto_list.html', contexto)
