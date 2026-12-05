
from django import forms

from .models import Cliente, DetalleCotizacion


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
