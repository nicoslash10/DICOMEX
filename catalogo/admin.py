from django.contrib import admin
from django.utils.html import format_html
from .models import Categoria, Marca, Fabricante, Producto, Inventario


# ---------------- Personalizacion ----------------

admin.site.site_header = 'Administración DICOMEX'
admin.site.site_title = 'DICOMEX'
admin.site.index_title = 'Panel administrativo DICOMEX'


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
        'fabricante',
        'mostrar_precio_unitario',
        'mostrar_precio_mayorista',
        'mostrar_precio_caja',
        'mostrar_stock',
        'destacado',
        'visible',
    )

    search_fields = (
        'nombre',
        'descripcion',
        'marca__nombre',
        'fabricante__nombre',
    )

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

    list_select_related = (
        'categoria',
        'marca',
        'fabricante',
        'inventario',
    )

    list_per_page = 20

    def mostrar_precio_unitario(self, obj):
        return f'${obj.precio_unitario:,}'.replace(',', '.')

    mostrar_precio_unitario.short_description = 'Precio unitario'
    mostrar_precio_unitario.admin_order_field = 'precio_unitario'

    def mostrar_precio_mayorista(self, obj):
        return f'${obj.precio_mayorista:,}'.replace(',', '.')

    mostrar_precio_mayorista.short_description = 'Precio mayorista'
    mostrar_precio_mayorista.admin_order_field = 'precio_mayorista'

    def mostrar_precio_caja(self, obj):
        return f'${obj.precio_caja:,}'.replace(',', '.')

    mostrar_precio_caja.short_description = 'Precio caja'
    mostrar_precio_caja.admin_order_field = 'precio_caja'

    def mostrar_stock(self, obj):

        if not hasattr(obj, 'inventario'):
            return format_html(
                '<span style="color: {};">{}</span>',
                '#d97706',
                'Sin inventario'
            )

        stock = obj.inventario.stock

        if stock > 0:
            return format_html(
                '<span style="color: green;">{} unidades</span>',
                stock
            )

        return format_html(
            '<span style="color: {};">{}</span>',
            'red',
            'Agotado'
        )

    mostrar_stock.short_description = 'Stock'


# ---------------- Inventario ----------------

@admin.register(Inventario)
class InventarioAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'producto',
        'stock',
        'estado_stock',
        'actualizado',
    )

    search_fields = (
        'producto__nombre',
        'producto__marca__nombre',
    )

    list_filter = (
        'producto__categoria',
        'producto__marca',
    )

    list_editable = ('stock',)

    ordering = ('producto__nombre',)

    readonly_fields = ('actualizado',)

    list_select_related = ('producto',)

    list_per_page = 20

    def estado_stock(self, obj):

        if obj.stock > 0:
            return format_html(
                '<span style="color: {};">{}</span>',
                'green',
                'Disponible'
            )

        return format_html(
            '<span style="color: {};">{}</span>',
            'red',
            'Agotado'
        )

    estado_stock.short_description = 'Disponibilidad'