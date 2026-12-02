from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator


# ---------------- Categoria ----------------

class Categoria(models.Model):

    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    imagen = models.ImageField(upload_to='categorias/', blank=True)

    def __str__(self):
        return self.nombre


# ---------------- Marca ----------------

class Marca(models.Model):

    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre


# ---------------- Fabricante ----------------

class Fabricante(models.Model):

    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre


# ---------------- Producto ----------------

class Producto(models.Model):

    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    presentacion = models.CharField(max_length=100)

    precio_unitario = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    precio_mayorista = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    unidades_por_caja = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    precio_caja = models.PositiveIntegerField(default=0)

    imagen = models.ImageField(
        upload_to='productos/',
        blank=True
    )

    destacado = models.BooleanField(default=False)
    visible = models.BooleanField(default=True)

    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    # Relaciones

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT
    )

    marca = models.ForeignKey(
        Marca,
        on_delete=models.PROTECT
    )

    fabricante = models.ForeignKey(
        Fabricante,
        on_delete=models.PROTECT
    )

    # Validaciones

    def clean(self):

        super().clean()

        if self.precio_mayorista is not None and self.precio_unitario is not None:

            if self.precio_mayorista > self.precio_unitario:

                raise ValidationError({
                    'precio_mayorista':
                    'El precio mayorista no puede superar al precio unitario.'
                })

    def __str__(self):
        return self.nombre


# ---------------- Inventario ----------------

class Inventario(models.Model):

    producto = models.OneToOneField(
        Producto,
        on_delete=models.CASCADE
    )

    stock = models.PositiveIntegerField(default=0)

    actualizado = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.producto.nombre} - {self.stock}'

