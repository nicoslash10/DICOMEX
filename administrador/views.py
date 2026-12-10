from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Count
from django.db.models.deletion import ProtectedError
from django.core.paginator import Paginator

from catalogo.models import Producto, Categoria, Marca, Inventario, Fabricante

from .forms import (
	ProductoForm,
	InventarioForm,
	CategoriaForm,
	MarcaForm,
	FabricanteForm
)


# ---------------- Verificar acceso administrativo ----------------

def verificar_acceso(request):

	if not request.user.is_staff:

		raise PermissionDenied

	if not request.user.is_superuser:

		if not request.user.groups.filter(
			name__in=[
				'Administrador',
				'Encargado de inventario'
			]
		).exists():

			raise PermissionDenied


# ---------------- Panel de administracion ----------------

@login_required
def dashboard(request):

	verificar_acceso(request)

	total_productos = Producto.objects.count()
	total_categorias = Categoria.objects.count()
	total_marcas = Marca.objects.count()

	total_stock_bajo = Inventario.objects.filter(
		stock__lte=10
	).count()

	productos_recientes = Producto.objects.select_related(
		'categoria',
		'marca',
		'inventario'
	).order_by('-id')[:5]

	productos_stock_bajo = Inventario.objects.select_related(
		'producto'
	).filter(
		stock__lte=10
	).order_by('stock')[:5]

	contexto = {
		'total_productos': total_productos,
		'total_categorias': total_categorias,
		'total_marcas': total_marcas,
		'total_stock_bajo': total_stock_bajo,
		'productos_recientes': productos_recientes,
		'productos_stock_bajo': productos_stock_bajo,
	}

	return render(
		request,
		'administrador/dashboard.html',
		contexto
	)


# ============================================================
# ADMINISTRACION DE PRODUCTOS
# ============================================================


# ---------------- Listar productos ----------------

@login_required
@permission_required(
	'catalogo.view_producto',
	raise_exception=True
)
def producto_list(request):

	verificar_acceso(request)

	# Obtener parametros de busqueda y filtros

	query = request.GET.get('q', '').strip()
	categoria = request.GET.get('categoria', '')
	marca = request.GET.get('marca', '')
	estado = request.GET.get('estado', '')

	# Obtener productos

	productos = Producto.objects.select_related(
		'categoria',
		'marca',
		'fabricante',
		'inventario'
	).order_by('nombre', 'id')

	# Buscar productos

	if query:

		productos = productos.filter(
			Q(nombre__icontains=query) |
			Q(descripcion__icontains=query) |
			Q(marca__nombre__icontains=query) |
			Q(categoria__nombre__icontains=query) |
			Q(fabricante__nombre__icontains=query)
		)

	# Filtrar por categoria

	if categoria.isdigit():

		productos = productos.filter(
			categoria_id=categoria
		)

	# Filtrar por marca

	if marca.isdigit():

		productos = productos.filter(
			marca_id=marca
		)

	# Filtrar por estado

	if estado == 'visible':

		productos = productos.filter(
			visible=True
		)

	elif estado == 'oculto':

		productos = productos.filter(
			visible=False
		)

	# Contar productos encontrados

	total_productos = productos.count()

	# Paginacion

	paginador = Paginator(productos, 10)
	pagina = request.GET.get('page')
	listado_productos = paginador.get_page(pagina)

	# Datos enviados al template

	contexto = {
		'listado_productos': listado_productos,
		'total_productos': total_productos,
		'categorias': Categoria.objects.order_by('nombre'),
		'marcas': Marca.objects.order_by('nombre'),
		'query': query,
		'categoria_seleccionada': categoria,
		'marca_seleccionada': marca,
		'estado_seleccionado': estado,
	}

	return render(
		request,
		'administrador/productos/producto_list.html',
		contexto
	)


# ---------------- Registrar producto ----------------

@login_required
@permission_required(
	'catalogo.add_producto',
	raise_exception=True
)
def producto_create(request):

	verificar_acceso(request)

	# Verificar permiso para registrar inventario

	if not request.user.has_perm('catalogo.add_inventario'):

		raise PermissionDenied

	# Procesar formulario

	if request.method == 'POST':

		formulario = ProductoForm(
			request.POST,
			request.FILES
		)

		formulario_inventario = InventarioForm(
			request.POST
		)

		# Validar formularios

		if formulario.is_valid() and formulario_inventario.is_valid():

			with transaction.atomic():

				producto = formulario.save()

				inventario = formulario_inventario.save(
					commit=False
				)

				inventario.producto = producto
				inventario.save()

			messages.success(
				request,
				'Producto registrado correctamente.'
			)

			return redirect('admin_producto_list')

		messages.error(
			request,
			'Revise los datos ingresados en el formulario.'
		)

	else:

		formulario = ProductoForm()
		formulario_inventario = InventarioForm()

	# Datos enviados al template

	contexto = {
		'formulario': formulario,
		'formulario_inventario': formulario_inventario,
		'titulo': 'Registrar producto',
		'texto_boton': 'Registrar producto',
		'producto': None,
	}

	return render(
		request,
		'administrador/productos/producto_form.html',
		contexto
	)


# ---------------- Editar producto ----------------

@login_required
@permission_required(
	'catalogo.change_producto',
	raise_exception=True
)
def producto_update(request, id):

	verificar_acceso(request)

	# Obtener producto

	producto = get_object_or_404(
		Producto,
		id=id
	)

	# Obtener inventario existente

	inventario = Inventario.objects.filter(
		producto=producto
	).first()

	# Verificar permiso de inventario

	if inventario is None:

		if not request.user.has_perm('catalogo.add_inventario'):

			raise PermissionDenied

	else:

		if not request.user.has_perm('catalogo.change_inventario'):

			raise PermissionDenied

	# Procesar formulario

	if request.method == 'POST':

		formulario = ProductoForm(
			request.POST,
			request.FILES,
			instance=producto
		)

		formulario_inventario = InventarioForm(
			request.POST,
			instance=inventario
		)

		# Validar formularios

		if formulario.is_valid() and formulario_inventario.is_valid():

			with transaction.atomic():

				producto = formulario.save()

				inventario = formulario_inventario.save(
					commit=False
				)

				inventario.producto = producto
				inventario.save()

			messages.success(
				request,
				'Producto actualizado correctamente.'
			)

			return redirect('admin_producto_list')

		messages.error(
			request,
			'Revise los datos ingresados en el formulario.'
		)

	else:

		formulario = ProductoForm(
			instance=producto
		)

		formulario_inventario = InventarioForm(
			instance=inventario
		)

	# Datos enviados al template

	contexto = {
		'formulario': formulario,
		'formulario_inventario': formulario_inventario,
		'titulo': 'Editar producto',
		'texto_boton': 'Guardar cambios',
		'producto': producto,
	}

	return render(
		request,
		'administrador/productos/producto_form.html',
		contexto
	)


# ---------------- Eliminar producto ----------------

@login_required
@permission_required(
	'catalogo.delete_producto',
	raise_exception=True
)
def producto_delete(request, id):

	verificar_acceso(request)

	# Obtener producto

	producto = get_object_or_404(
		Producto,
		id=id
	)

	# Verificar permiso para eliminar inventario asociado

	if Inventario.objects.filter(producto=producto).exists():

		if not request.user.has_perm('catalogo.delete_inventario'):

			raise PermissionDenied

	# Confirmar eliminacion

	if request.method == 'POST':

		try:

			producto.delete()

			messages.success(
				request,
				'Producto eliminado correctamente.'
			)

		except ProtectedError:

			messages.error(
				request,
				'No se puede eliminar este producto porque '
				'esta asociado a una o mas cotizaciones. '
				'Puede ocultarlo desde la opcion editar.'
			)

		return redirect('admin_producto_list')

	# Datos enviados al template

	contexto = {
		'producto': producto,
	}

	return render(
		request,
		'administrador/productos/producto_confirm_delete.html',
		contexto
	)


# ============================================================
# ADMINISTRACION DE CATEGORIAS
# ============================================================


# ---------------- Listar categorias ----------------

@login_required
@permission_required(
	'catalogo.view_categoria',
	raise_exception=True
)
def categoria_list(request):

	verificar_acceso(request)

	# Obtener parametro de busqueda

	query = request.GET.get('q', '').strip()

	# Obtener categorias

	categorias = Categoria.objects.annotate(
		total_productos=Count('producto')
	).order_by('nombre', 'id')

	# Buscar categorias

	if query:

		categorias = categorias.filter(
			Q(nombre__icontains=query) |
			Q(descripcion__icontains=query)
		)

	# Contar categorias encontradas

	total_categorias = categorias.count()

	# Paginacion

	paginador = Paginator(categorias, 10)
	pagina = request.GET.get('page')
	listado_categorias = paginador.get_page(pagina)

	# Datos enviados al template

	contexto = {
		'listado_categorias': listado_categorias,
		'total_categorias': total_categorias,
		'query': query,
	}

	return render(
		request,
		'administrador/categorias/categoria_list.html',
		contexto
	)


# ---------------- Detalle de categoria ----------------

@login_required
@permission_required(
	(
		'catalogo.view_categoria',
		'catalogo.view_producto',
		'catalogo.view_inventario'
	),
	raise_exception=True
)
def categoria_detail(request, id):

	verificar_acceso(request)

	# Obtener categoria

	categoria = get_object_or_404(
		Categoria,
		id=id
	)

	# Obtener productos asociados

	productos = Producto.objects.filter(
		categoria=categoria
	).select_related(
		'categoria',
		'marca',
		'fabricante',
		'inventario'
	).order_by('nombre', 'id')

	# Contadores de productos

	total_productos = productos.count()

	total_visibles = productos.filter(
		visible=True
	).count()

	total_ocultos = productos.filter(
		visible=False
	).count()

	# Paginacion

	paginador = Paginator(productos, 10)
	pagina = request.GET.get('page')
	listado_productos = paginador.get_page(pagina)

	# Datos enviados al template

	contexto = {
		'categoria': categoria,
		'listado_productos': listado_productos,
		'total_productos': total_productos,
		'total_visibles': total_visibles,
		'total_ocultos': total_ocultos,
	}

	return render(
		request,
		'administrador/categorias/categoria_detail.html',
		contexto
	)


# ---------------- Registrar categoria ----------------

@login_required
@permission_required(
	('catalogo.view_categoria', 'catalogo.add_categoria'),
	raise_exception=True
)
def categoria_create(request):

	verificar_acceso(request)

	# Procesar formulario

	if request.method == 'POST':

		formulario = CategoriaForm(
			request.POST,
			request.FILES
		)

		if formulario.is_valid():

			formulario.save()

			messages.success(
				request,
				'Categoría registrada correctamente.'
			)

			return redirect('admin_categoria_list')

		messages.error(
			request,
			'Revise los datos ingresados en el formulario.'
		)

	else:

		formulario = CategoriaForm()

	# Datos enviados al template

	contexto = {
		'formulario': formulario,
		'titulo': 'Agregar categoría',
		'texto_boton': 'Guardar categoría',
		'categoria': None,
	}

	return render(
		request,
		'administrador/categorias/categoria_form.html',
		contexto
	)


# ---------------- Editar categoria ----------------

@login_required
@permission_required(
	('catalogo.view_categoria', 'catalogo.change_categoria'),
	raise_exception=True
)
def categoria_update(request, id):

	verificar_acceso(request)

	# Obtener categoria

	categoria = get_object_or_404(
		Categoria,
		id=id
	)

	# Procesar formulario

	if request.method == 'POST':

		formulario = CategoriaForm(
			request.POST,
			request.FILES,
			instance=categoria
		)

		if formulario.is_valid():

			formulario.save()

			messages.success(
				request,
				'Categoría actualizada correctamente.'
			)

			return redirect('admin_categoria_list')

		messages.error(
			request,
			'Revise los datos ingresados en el formulario.'
		)

	else:

		formulario = CategoriaForm(
			instance=categoria
		)

	# Datos enviados al template

	contexto = {
		'formulario': formulario,
		'titulo': 'Editar categoría',
		'texto_boton': 'Guardar cambios',
		'categoria': categoria,
	}

	return render(
		request,
		'administrador/categorias/categoria_form.html',
		contexto
	)


# ---------------- Eliminar categoria ----------------

@login_required
@permission_required(
	('catalogo.view_categoria', 'catalogo.delete_categoria'),
	raise_exception=True
)
def categoria_delete(request, id):

	verificar_acceso(request)

	# Obtener categoria

	categoria = get_object_or_404(
		Categoria,
		id=id
	)

	# Contar productos asociados

	total_productos = Producto.objects.filter(
		categoria=categoria
	).count()

	# Confirmar eliminacion

	if request.method == 'POST':

		try:

			categoria.delete()

			messages.success(
				request,
				'Categoría eliminada correctamente.'
			)

		except ProtectedError:

			messages.error(
				request,
				'No se puede eliminar esta categoría porque '
				'tiene productos asociados.'
			)

		return redirect('admin_categoria_list')

	# Datos enviados al template

	contexto = {
		'categoria': categoria,
		'total_productos': total_productos,
	}

	return render(
		request,
		'administrador/categorias/categoria_confirm_delete.html',
		contexto
	)


# ============================================================
# ADMINISTRACION DE MARCAS
# ============================================================


# ---------------- Listar marcas ----------------

@login_required
@permission_required(
	'catalogo.view_marca',
	raise_exception=True
)
def marca_list(request):

	verificar_acceso(request)

	# Obtener parametro de busqueda

	query = request.GET.get('q', '').strip()

	# Obtener marcas

	marcas = Marca.objects.annotate(
		total_productos=Count('producto')
	).order_by('nombre', 'id')

	# Buscar marcas

	if query:

		marcas = marcas.filter(
			nombre__icontains=query
		)

	# Contar marcas encontradas

	total_marcas = marcas.count()

	# Paginacion

	paginador = Paginator(marcas, 10)
	pagina = request.GET.get('page')
	listado_marcas = paginador.get_page(pagina)

	# Datos enviados al template

	contexto = {
		'listado_marcas': listado_marcas,
		'total_marcas': total_marcas,
		'query': query,
	}

	return render(
		request,
		'administrador/marcas/marca_list.html',
		contexto
	)


# ---------------- Detalle de marca ----------------

@login_required
@permission_required(
	(
		'catalogo.view_marca',
		'catalogo.view_producto',
		'catalogo.view_inventario'
	),
	raise_exception=True
)
def marca_detail(request, id):

	verificar_acceso(request)

	# Obtener marca

	marca = get_object_or_404(
		Marca,
		id=id
	)

	# Obtener productos asociados

	productos = Producto.objects.filter(
		marca=marca
	).select_related(
		'categoria',
		'marca',
		'fabricante',
		'inventario'
	).order_by('nombre', 'id')

	# Contadores de productos

	total_productos = productos.count()

	total_visibles = productos.filter(
		visible=True
	).count()

	total_ocultos = productos.filter(
		visible=False
	).count()

	# Paginacion

	paginador = Paginator(productos, 10)
	pagina = request.GET.get('page')
	listado_productos = paginador.get_page(pagina)

	# Datos enviados al template

	contexto = {
		'marca': marca,
		'listado_productos': listado_productos,
		'total_productos': total_productos,
		'total_visibles': total_visibles,
		'total_ocultos': total_ocultos,
	}

	return render(
		request,
		'administrador/marcas/marca_detail.html',
		contexto
	)


# ---------------- Registrar marca ----------------

@login_required
@permission_required(
	('catalogo.view_marca', 'catalogo.add_marca'),
	raise_exception=True
)
def marca_create(request):

	verificar_acceso(request)

	# Procesar formulario

	if request.method == 'POST':

		formulario = MarcaForm(
			request.POST,
			request.FILES
		)

		if formulario.is_valid():

			formulario.save()

			messages.success(
				request,
				'Marca registrada correctamente.'
			)

			return redirect('admin_marca_list')

		messages.error(
			request,
			'Revise los datos ingresados en el formulario.'
		)

	else:

		formulario = MarcaForm()

	# Datos enviados al template

	contexto = {
		'formulario': formulario,
		'titulo': 'Agregar marca',
		'texto_boton': 'Guardar marca',
		'marca': None,
	}

	return render(
		request,
		'administrador/marcas/marca_form.html',
		contexto
	)


# ---------------- Editar marca ----------------

@login_required
@permission_required(
	('catalogo.view_marca', 'catalogo.change_marca'),
	raise_exception=True
)
def marca_update(request, id):

	verificar_acceso(request)

	# Obtener marca

	marca = get_object_or_404(
		Marca,
		id=id
	)

	# Procesar formulario

	if request.method == 'POST':

		formulario = MarcaForm(
			request.POST,
			request.FILES,
			instance=marca
		)

		if formulario.is_valid():

			formulario.save()

			messages.success(
				request,
				'Marca actualizada correctamente.'
			)

			return redirect('admin_marca_list')

		messages.error(
			request,
			'Revise los datos ingresados en el formulario.'
		)

	else:

		formulario = MarcaForm(
			instance=marca
		)

	# Datos enviados al template

	contexto = {
		'formulario': formulario,
		'titulo': 'Editar marca',
		'texto_boton': 'Guardar cambios',
		'marca': marca,
	}

	return render(
		request,
		'administrador/marcas/marca_form.html',
		contexto
	)


# ---------------- Eliminar marca ----------------

@login_required
@permission_required(
	('catalogo.view_marca', 'catalogo.delete_marca'),
	raise_exception=True
)
def marca_delete(request, id):

	verificar_acceso(request)

	# Obtener marca

	marca = get_object_or_404(
		Marca,
		id=id
	)

	# Contar productos asociados

	total_productos = Producto.objects.filter(
		marca=marca
	).count()

	# Confirmar eliminacion

	if request.method == 'POST':

		try:

			marca.delete()

			messages.success(
				request,
				'Marca eliminada correctamente.'
			)

		except ProtectedError:

			messages.error(
				request,
				'No se puede eliminar esta marca porque '
				'tiene productos asociados.'
			)

		return redirect('admin_marca_list')

	# Datos enviados al template

	contexto = {
		'marca': marca,
		'total_productos': total_productos,
	}

	return render(
		request,
		'administrador/marcas/marca_confirm_delete.html',
		contexto
	)


# ============================================================
# ADMINISTRACION DE FABRICANTES
# ============================================================


# ---------------- Listar fabricantes ----------------

@login_required
@permission_required(
	'catalogo.view_fabricante',
	raise_exception=True
)
def fabricante_list(request):

	verificar_acceso(request)

	# Obtener parametro de busqueda

	query = request.GET.get('q', '').strip()

	# Obtener fabricantes

	fabricantes = Fabricante.objects.annotate(
		total_productos=Count('producto')
	).order_by('nombre', 'id')

	# Buscar fabricantes

	if query:

		fabricantes = fabricantes.filter(
			nombre__icontains=query
		)

	# Contar fabricantes encontrados

	total_fabricantes = fabricantes.count()

	# Paginacion

	paginador = Paginator(fabricantes, 10)
	pagina = request.GET.get('page')
	listado_fabricantes = paginador.get_page(pagina)

	# Datos enviados al template

	contexto = {
		'listado_fabricantes': listado_fabricantes,
		'total_fabricantes': total_fabricantes,
		'query': query,
	}

	return render(
		request,
		'administrador/fabricantes/fabricante_list.html',
		contexto
	)


# ---------------- Detalle de fabricante ----------------

@login_required
@permission_required(
	(
		'catalogo.view_fabricante',
		'catalogo.view_producto',
		'catalogo.view_inventario'
	),
	raise_exception=True
)
def fabricante_detail(request, id):

	verificar_acceso(request)

	# Obtener fabricante

	fabricante = get_object_or_404(
		Fabricante,
		id=id
	)

	# Obtener productos asociados

	productos = Producto.objects.filter(
		fabricante=fabricante
	).select_related(
		'categoria',
		'marca',
		'fabricante',
		'inventario'
	).order_by('nombre', 'id')

	# Contadores de productos

	total_productos = productos.count()

	total_visibles = productos.filter(
		visible=True
	).count()

	total_ocultos = productos.filter(
		visible=False
	).count()

	# Paginacion

	paginador = Paginator(productos, 10)
	pagina = request.GET.get('page')
	listado_productos = paginador.get_page(pagina)

	# Datos enviados al template

	contexto = {
		'fabricante': fabricante,
		'listado_productos': listado_productos,
		'total_productos': total_productos,
		'total_visibles': total_visibles,
		'total_ocultos': total_ocultos,
	}

	return render(
		request,
		'administrador/fabricantes/fabricante_detail.html',
		contexto
	)


# ---------------- Registrar fabricante ----------------

@login_required
@permission_required(
	('catalogo.view_fabricante', 'catalogo.add_fabricante'),
	raise_exception=True
)
def fabricante_create(request):

	verificar_acceso(request)

	# Procesar formulario

	if request.method == 'POST':

		formulario = FabricanteForm(
			request.POST,
			request.FILES
		)

		if formulario.is_valid():

			formulario.save()

			messages.success(
				request,
				'Fabricante registrado correctamente.'
			)

			return redirect('admin_fabricante_list')

		messages.error(
			request,
			'Revise los datos ingresados en el formulario.'
		)

	else:

		formulario = FabricanteForm()

	# Datos enviados al template

	contexto = {
		'formulario': formulario,
		'titulo': 'Agregar fabricante',
		'texto_boton': 'Guardar fabricante',
		'fabricante': None,
	}

	return render(
		request,
		'administrador/fabricantes/fabricante_form.html',
		contexto
	)


# ---------------- Editar fabricante ----------------

@login_required
@permission_required(
	('catalogo.view_fabricante', 'catalogo.change_fabricante'),
	raise_exception=True
)
def fabricante_update(request, id):

	verificar_acceso(request)

	# Obtener fabricante

	fabricante = get_object_or_404(
		Fabricante,
		id=id
	)

	# Procesar formulario

	if request.method == 'POST':

		formulario = FabricanteForm(
			request.POST,
			request.FILES,
			instance=fabricante
		)

		if formulario.is_valid():

			formulario.save()

			messages.success(
				request,
				'Fabricante actualizado correctamente.'
			)

			return redirect('admin_fabricante_list')

		messages.error(
			request,
			'Revise los datos ingresados en el formulario.'
		)

	else:

		formulario = FabricanteForm(
			instance=fabricante
		)

	# Datos enviados al template

	contexto = {
		'formulario': formulario,
		'titulo': 'Editar fabricante',
		'texto_boton': 'Guardar cambios',
		'fabricante': fabricante,
	}

	return render(
		request,
		'administrador/fabricantes/fabricante_form.html',
		contexto
	)


# ---------------- Eliminar fabricante ----------------

@login_required
@permission_required(
	('catalogo.view_fabricante', 'catalogo.delete_fabricante'),
	raise_exception=True
)
def fabricante_delete(request, id):

	verificar_acceso(request)

	# Obtener fabricante

	fabricante = get_object_or_404(
		Fabricante,
		id=id
	)

	# Contar productos asociados

	total_productos = Producto.objects.filter(
		fabricante=fabricante
	).count()

	# Confirmar eliminacion

	if request.method == 'POST':

		try:

			fabricante.delete()

			messages.success(
				request,
				'Fabricante eliminado correctamente.'
			)

		except ProtectedError:

			messages.error(
				request,
				'No se puede eliminar este fabricante porque '
				'tiene productos asociados.'
			)

		return redirect('admin_fabricante_list')

	# Datos enviados al template

	contexto = {
		'fabricante': fabricante,
		'total_productos': total_productos,
	}

	return render(
		request,
		'administrador/fabricantes/fabricante_confirm_delete.html',
		contexto
	)