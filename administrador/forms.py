from django import forms
from catalogo.models import Producto, Inventario, Categoria, Marca, Fabricante


# ---------------- Formulario de productos ----------------

class ProductoForm(forms.ModelForm):

	def __init__(self, *args, **kwargs):

		super().__init__(*args, **kwargs)

		# Opciones iniciales de los selectores

		self.fields['categoria'].empty_label = 'Selecciona una categoría'

		self.fields['marca'].empty_label = 'Selecciona una marca'

		self.fields['fabricante'].empty_label = 'Selecciona un fabricante'


	class Meta:

		model = Producto

		fields = (
			'nombre',
			'descripcion',
			'presentacion',
			'categoria',
			'marca',
			'fabricante',
			'precio_unitario',
			'precio_mayorista',
			'cantidad_minima_mayorista',
			'unidades_por_caja',
			'precio_caja',
			'imagen',
			'destacado',
			'visible',
		)

		labels = {
			'nombre': 'Nombre del producto',
			'descripcion': 'Descripción',
			'presentacion': 'Presentación',
			'categoria': 'Categoría',
			'marca': 'Marca',
			'fabricante': 'Fabricante',
			'precio_unitario': 'Precio unitario ($)',
			'precio_mayorista': 'Precio mayorista ($)',
			'cantidad_minima_mayorista': 'Cantidad mínima mayorista',
			'unidades_por_caja': 'Unidades por caja',
			'precio_caja': 'Precio por caja ($)',
			'imagen': 'Imagen del producto',
			'destacado': 'Producto destacado',
			'visible': 'Visible en el catálogo',
		}

		widgets = {

			'nombre': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ej: Galletas Tritón Vainilla',
			}),

			'descripcion': forms.Textarea(attrs={
				'class': 'form-control',
				'rows': 3,
				'placeholder': 'Describe el producto y sus características',
			}),

			'presentacion': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ej: Bolsa de 100 g',
			}),

			'categoria': forms.Select(attrs={
				'class': 'form-select',
			}),

			'marca': forms.Select(attrs={
				'class': 'form-select',
			}),

			'fabricante': forms.Select(attrs={
				'class': 'form-select',
			}),

			'precio_unitario': forms.NumberInput(attrs={
				'class': 'form-control',
				'min': 1,
				'placeholder': '$ 0',
			}),

			'precio_mayorista': forms.NumberInput(attrs={
				'class': 'form-control',
				'min': 1,
				'placeholder': '$ 0',
			}),

			'cantidad_minima_mayorista': forms.NumberInput(attrs={
				'class': 'form-control',
				'min': 2,
				'placeholder': 'Ej: 6',
			}),

			'unidades_por_caja': forms.NumberInput(attrs={
				'class': 'form-control',
				'min': 1,
				'placeholder': 'Ej: 24',
			}),

			'precio_caja': forms.NumberInput(attrs={
				'class': 'form-control',
				'min': 0,
				'placeholder': '$ 0',
			}),

			'imagen': forms.ClearableFileInput(attrs={
				'class': 'form-control',
				'accept': 'image/*',
			}),

			'destacado': forms.CheckboxInput(attrs={
				'class': 'form-check-input',
			}),

			'visible': forms.CheckboxInput(attrs={
				'class': 'form-check-input',
			}),

		}

		help_texts = {

			'precio_unitario':
				'Precio de venta por unidad.',

			'precio_mayorista':
				'No puede superar al precio unitario.',

			'cantidad_minima_mayorista':
				'Mínimo de unidades para precio mayorista.',

			'unidades_por_caja':
				'Unidades que contiene una caja.',

			'precio_caja':
				'Ingrese 0 si no se vende por caja.',

			'destacado':
				'Mostrar en la página de inicio.',

			'visible':
				'Mostrar en el catálogo público.',

		}


# ---------------- Formulario de inventario ----------------

class InventarioForm(forms.ModelForm):

	class Meta:

		model = Inventario

		fields = (
			'stock',
		)

		labels = {
			'stock': 'Stock disponible',
		}

		widgets = {

			'stock': forms.NumberInput(attrs={
				'class': 'form-control',
				'min': 0,
				'placeholder': '0',
			}),

		}

		help_texts = {

			'stock':
				'Total de unidades disponibles.',

		}


# ---------------- Formulario de categorias ----------------

class CategoriaForm(forms.ModelForm):

	class Meta:

		model = Categoria

		fields = (
			'nombre',
			'descripcion',
			'imagen',
		)

		labels = {

			'nombre': 'Nombre de la categoría',

			'descripcion': 'Descripción',

			'imagen': 'Imagen de la categoría',

		}

		widgets = {

			'nombre': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ej: Chocolates',
			}),

			'descripcion': forms.Textarea(attrs={
				'class': 'form-control',
				'rows': 3,
				'placeholder': 'Describe la categoría de productos',
			}),

			'imagen': forms.ClearableFileInput(attrs={
				'class': 'form-control',
				'accept': 'image/*',
			}),

		}

		help_texts = {

			'nombre':
				'Ingrese un nombre que identifique la categoría.',

			'descripcion':
				'Descripción opcional de la categoría.',

			'imagen':
				'Seleccione una imagen representativa de la categoría.',

		}

		error_messages = {

			'nombre': {

				'unique':
					'Ya existe una categoría con este nombre.',

			},

		}


# ---------------- Formulario de marcas ----------------

class MarcaForm(forms.ModelForm):

	class Meta:

		model = Marca

		fields = (
			'nombre',
			'imagen',
		)

		labels = {

			'nombre': 'Nombre de la marca',

			'imagen': 'Logo de la marca',

		}

		widgets = {

			'nombre': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ej: Costa',
			}),

			'imagen': forms.ClearableFileInput(attrs={
				'class': 'form-control',
				'accept': 'image/*',
			}),

		}

		help_texts = {

			'nombre':
				'Ingrese el nombre comercial de la marca.',

			'imagen':
				'Seleccione el logo de la marca. Campo opcional.',

		}

		error_messages = {

			'nombre': {

				'unique':
					'Ya existe una marca con este nombre.',

			},

		}


# ---------------- Formulario de fabricantes ----------------

class FabricanteForm(forms.ModelForm):

	class Meta:

		model = Fabricante

		fields = (
			'nombre',
			'imagen',
		)

		labels = {

			'nombre': 'Nombre del fabricante',

			'imagen': 'Logo del fabricante',

		}

		widgets = {

			'nombre': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ej: Carozzi S.A.',
			}),

			'imagen': forms.ClearableFileInput(attrs={
				'class': 'form-control',
				'accept': 'image/*',
			}),

		}

		help_texts = {

			'nombre':
				'Ingrese el nombre de la empresa fabricante.',

			'imagen':
				'Seleccione el logo del fabricante. Campo opcional.',

		}

		error_messages = {

			'nombre': {

				'unique':
					'Ya existe un fabricante con este nombre.',

			},

		}