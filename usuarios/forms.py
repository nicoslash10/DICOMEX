from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.forms import UserCreationForm, SetPasswordForm


Usuario = get_user_model()


# ---------------- Registrar usuario ----------------

class UsuarioForm(UserCreationForm):

	email = forms.EmailField(
		label='Correo electrónico',
		required=True,
		widget=forms.EmailInput(attrs={
			'class': 'form-control',
			'placeholder': 'ejemplo@correo.com'
		})
	)

	grupo = forms.ChoiceField(
		label='Tipo de cuenta',
		choices=[],
		required=True,
		widget=forms.Select(attrs={
			'class': 'form-select'
		})
	)

	class Meta:

		model = Usuario

		fields = (
			'username',
			'email',
			'grupo',
			'password1',
			'password2'
		)

		labels = {
			'username': 'Nombre de usuario'
		}

		widgets = {
			'username': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ingrese nombre de usuario'
			})
		}


	def __init__(self, *args, **kwargs):

		super().__init__(*args, **kwargs)


		# Tipos de cuenta disponibles

		grupos = Group.objects.filter(
			name__in=[
				'Administrador',
				'Encargado de inventario'
			]
		).order_by('name')

		opciones = [
			('', 'Seleccione un rol'),
			('superusuario', 'Superusuario')
		]

		for grupo in grupos:

			opciones.append(
				(str(grupo.id), grupo.name)
			)

		self.fields['grupo'].choices = opciones


		# Configuracion de los campos

		self.fields['username'].help_text = (
			'Ingrese un nombre de usuario único.'
		)

		self.fields['password1'].label = 'Contraseña'

		self.fields['password1'].widget.attrs.update({
			'class': 'form-control',
			'placeholder': 'Ingrese una contraseña',
			'autocomplete': 'new-password'
		})

		self.fields['password2'].label = 'Confirmar contraseña'

		self.fields['password2'].widget.attrs.update({
			'class': 'form-control',
			'placeholder': 'Repita la contraseña',
			'autocomplete': 'new-password'
		})


	# Validar nombre de usuario

	def clean_username(self):

		username = self.cleaned_data['username'].strip()

		if Usuario.objects.filter(
			username__iexact=username
		).exists():

			raise forms.ValidationError(
				'Ese nombre de usuario ya está registrado.'
			)

		return username


	# Validar correo electronico

	def clean_email(self):

		email = self.cleaned_data['email'].strip().lower()

		if Usuario.objects.filter(
			email__iexact=email
		).exists():

			raise forms.ValidationError(
				'Ese correo electrónico ya está registrado.'
			)

		return email


	# Validar tipo de cuenta

	def clean_grupo(self):

		grupo = self.cleaned_data['grupo']

		if grupo == 'superusuario':

			return 'superusuario'

		try:

			return Group.objects.get(
				id=grupo,
				name__in=[
					'Administrador',
					'Encargado de inventario'
				]
			)

		except (Group.DoesNotExist, ValueError):

			raise forms.ValidationError(
				'El tipo de cuenta seleccionado no es válido.'
			)


# ---------------- Editar usuario ----------------

class UsuarioEditarForm(forms.ModelForm):

	email = forms.EmailField(
		label='Correo electrónico',
		required=True,
		widget=forms.EmailInput(attrs={
			'class': 'form-control',
			'placeholder': 'ejemplo@correo.com'
		})
	)

	grupo = forms.ModelChoiceField(
		label='Tipo de cuenta',
		queryset=Group.objects.filter(
			name__in=[
				'Administrador',
				'Encargado de inventario'
			]
		).order_by('name'),
		empty_label='Seleccione un rol',
		required=True,
		widget=forms.Select(attrs={
			'class': 'form-select'
		})
	)

	class Meta:

		model = Usuario

		fields = (
			'username',
			'email',
			'grupo'
		)

		labels = {
			'username': 'Nombre de usuario'
		}

		widgets = {
			'username': forms.TextInput(attrs={
				'class': 'form-control',
				'placeholder': 'Ingrese nombre de usuario'
			})
		}


	def __init__(self, *args, **kwargs):

		super().__init__(*args, **kwargs)

		self.fields['username'].help_text = (
			'Ingrese un nombre de usuario único.'
		)

		if self.instance.pk:

			self.fields['grupo'].initial = (
				self.instance.groups.filter(
					name__in=[
						'Administrador',
						'Encargado de inventario'
					]
				).first()
			)


	# Validar nombre de usuario

	def clean_username(self):

		username = self.cleaned_data['username'].strip()

		if Usuario.objects.filter(
			username__iexact=username
		).exclude(
			pk=self.instance.pk
		).exists():

			raise forms.ValidationError(
				'Ese nombre de usuario ya está registrado.'
			)

		return username


	# Validar correo electronico

	def clean_email(self):

		email = self.cleaned_data['email'].strip().lower()

		if Usuario.objects.filter(
			email__iexact=email
		).exclude(
			pk=self.instance.pk
		).exists():

			raise forms.ValidationError(
				'Ese correo electrónico ya está registrado.'
			)

		return email


# ---------------- Cambiar contrasena ----------------

class UsuarioPasswordForm(SetPasswordForm):

	def __init__(self, *args, **kwargs):

		super().__init__(*args, **kwargs)

		self.fields['new_password1'].label = (
			'Nueva contraseña'
		)

		self.fields['new_password1'].widget.attrs.update({
			'class': 'form-control',
			'placeholder': 'Ingrese la nueva contraseña',
			'autocomplete': 'new-password'
		})

		self.fields['new_password2'].label = (
			'Confirmar nueva contraseña'
		)

		self.fields['new_password2'].widget.attrs.update({
			'class': 'form-control',
			'placeholder': 'Repita la nueva contraseña',
			'autocomplete': 'new-password'
		})