
from django import forms

from catalogo.models import DetalleCotizacion


# ---------------- Formulario Agregar Producto ----------------

class AgregarProductoForm(forms.Form):

	tipo_presentacion = forms.ChoiceField(
		label='Presentación',
		choices=DetalleCotizacion.TIPOS_PRESENTACION,
		widget=forms.Select(attrs={
			'class': 'form-select',
		})
	)

	cantidad = forms.IntegerField(
		label='Cantidad',
		min_value=1,
		initial=1,
		widget=forms.NumberInput(attrs={
			'class': 'form-control',
			'min': 1,
		})
	)


# ---------------- Formulario Cantidad ----------------

class CantidadForm(forms.Form):

	cantidad = forms.IntegerField(
		label='Cantidad',
		min_value=1,
		widget=forms.NumberInput(attrs={
			'class': 'form-control',
			'min': 1,
		})
	)


# ---------------- Formulario Actualizar Carrito ----------------

class ActualizarCarritoForm(forms.Form):

	tipo_presentacion = forms.ChoiceField(
		label='Presentación',
		choices=DetalleCotizacion.TIPOS_PRESENTACION,
		widget=forms.Select(attrs={
			'class': 'form-select form-select-sm',
		})
	)

	cantidad = forms.IntegerField(
		label='Cantidad',
		min_value=1,
		widget=forms.NumberInput(attrs={
			'class': 'form-control form-control-sm',
			'min': 1,
		})
	)
