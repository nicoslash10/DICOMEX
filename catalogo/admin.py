from django.contrib import admin
from .models import Categoria, Marca, Fabricante, Producto, Inventario


# ---------------- Categoria ----------------

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')
    search_fields = ('nombre',)
    ordering = ('nombre',)


# ---------------- Marca ----------------

@admin.register(Marca)
class MarcaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')
    search_fields = ('nombre',)
    ordering = ('nombre',)


# ---------------- Fabricante ----------------

@admin.register(Fabricante)
class FabricanteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')
    search_fields = ('nombre',)
    ordering = ('nombre',)


# ---------------- Producto ----------------

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'nombre',
        'categoria',
        'marca',
        'precio_unitario',
        'precio_mayorista',
        'precio_caja',
        'destacado',
        'visible',
    )

    search_fields = ('nombre', 'descripcion')

    list_filter = (
        'categoria',
        'marca',
        'fabricante',
        'destacado',
        'visible',
    )

    list_editable = ('destacado', 'visible')

    ordering = ('nombre',)

    readonly_fields = ('creado', 'actualizado')


# ---------------- Inventario ----------------

@admin.register(Inventario)
class InventarioAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'producto',
        'stock',
        'actualizado',
    )

    search_fields = ('producto__nombre',)
    list_editable = ('stock',)
    ordering = ('producto__nombre',)
    readonly_fields = ('actualizado',)