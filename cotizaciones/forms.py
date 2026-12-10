
from django import forms

from catalogo.models import Cliente


# ---------------- Formulario Cliente ----------------

class ClienteForm(forms.ModelForm):

	class Meta:

		model = Cliente

		fields = (
			'nombre',
			'correo',
			'telefono',
		)

		labels = {
			'nombre': 'Nombre completo',
			'correo': 'Correo electrónico',
			'telefono': 'Teléfono',
		}

		widgets = {
			'nombre': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ingrese su nombre completo',
			}),

			'correo': forms.EmailInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ingrese su correo electrónico',
			}),

			'telefono': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': '+56 9 1234 5678',
			}),
		}


# ---------------- Formulario Cotizacion ----------------

class CotizacionForm(forms.Form):

	observacion = forms.CharField(
		label='Observaciones',
		required=False,
		max_length=500,
		widget=forms.Textarea(attrs={
			'class': 'form-control',
			'rows': 3,
			'placeholder': 'Ingrese una observación si lo necesita',
		})
	)


# ---------------- Recuperar Cotizacion ----------------

class RecuperarCotizacionForm(forms.Form):

	codigo = forms.UUIDField(
		label='Código de cotización',
		widget=forms.TextInput(attrs={
			'class': 'form-control',
			'placeholder': 'Ingrese el código de su cotización',
		})
	)

	correo = forms.EmailField(
		label='Correo electrónico',
		widget=forms.EmailInput(attrs={
			'class': 'form-control',
			'placeholder': 'Ingrese su correo electrónico',
		})
	)
