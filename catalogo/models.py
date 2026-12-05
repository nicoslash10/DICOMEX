

import uuid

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

    cantidad_minima_mayorista = models.PositiveIntegerField(
        default=6,
        validators=[MinValueValidator(2)]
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

    # Obtener precio segun cantidad y presentacion

    def obtener_precio(self, cantidad, tipo='UNIDAD'):

        if cantidad < 1:

            raise ValidationError(
                'La cantidad debe ser mayor que cero.'
            )

        if tipo == 'CAJA':

            if self.precio_caja <= 0:

                raise ValidationError(
                    'Este producto no tiene precio por caja.'
                )

            return self.precio_caja

        if tipo != 'UNIDAD':

            raise ValidationError(
                'Tipo de presentacion no valido.'
            )

        if cantidad >= self.cantidad_minima_mayorista:

            return self.precio_mayorista

        return self.precio_unitario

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


# ---------------- Cliente ----------------

class Cliente(models.Model):

    nombre = models.CharField(max_length=150)

    correo = models.EmailField()

    telefono = models.CharField(
        max_length=20,
        blank=True
    )

    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


# ---------------- Cotizacion ----------------

class Cotizacion(models.Model):

    codigo = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='cotizaciones'
    )

    fecha = models.DateTimeField(auto_now_add=True)

    observacion = models.TextField(blank=True)

    # Calcular total de la cotizacion

    @property
    def total(self):

        return sum(
            detalle.subtotal
            for detalle in self.detalles.all()
        )

    def __str__(self):
        return f'Cotizacion {self.codigo}'


# ---------------- Detalle Cotizacion ----------------

class DetalleCotizacion(models.Model):

    TIPOS_PRESENTACION = [
        ('UNIDAD', 'Unidad'),
        ('CAJA', 'Caja'),
    ]

    cotizacion = models.ForeignKey(
        Cotizacion,
        on_delete=models.CASCADE,
        related_name='detalles'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT
    )

    tipo_presentacion = models.CharField(
        max_length=10,
        choices=TIPOS_PRESENTACION,
        default='UNIDAD'
    )

    cantidad = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    precio_aplicado = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    unidades_por_presentacion = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    # Calcular cantidad total de unidades

    @property
    def unidades_totales(self):

        return self.cantidad * self.unidades_por_presentacion

    # Calcular subtotal del producto

    @property
    def subtotal(self):

        return self.cantidad * self.precio_aplicado

    def __str__(self):
        return f'{self.producto.nombre} x {self.cantidad}'
