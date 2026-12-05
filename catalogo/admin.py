
from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Categoria,
    Marca,
    Fabricante,
    Producto,
    Inventario,
    Cliente,
    Cotizacion,
    DetalleCotizacion,
)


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
        'cantidad_minima_mayorista',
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


# ---------------- Cliente ----------------

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'nombre',
        'correo',
        'telefono',
        'creado',
    )

    search_fields = (
        'nombre',
        'correo',
        'telefono',
    )

    ordering = ('nombre',)

    readonly_fields = ('creado',)

    list_per_page = 20


# ---------------- Detalle Cotizacion ----------------

class DetalleCotizacionInline(admin.TabularInline):

    model = DetalleCotizacion

    fields = (
        'producto',
        'tipo_presentacion',
        'cantidad',
        'unidades_por_presentacion',
        'precio_aplicado',
        'mostrar_subtotal',
    )

    readonly_fields = (
        'producto',
        'tipo_presentacion',
        'cantidad',
        'unidades_por_presentacion',
        'precio_aplicado',
        'mostrar_subtotal',
    )

    extra = 0

    can_delete = False

    def mostrar_subtotal(self, obj):
        return f'${obj.subtotal:,}'.replace(',', '.')

    mostrar_subtotal.short_description = 'Subtotal'

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


# ---------------- Cotizacion ----------------

@admin.register(Cotizacion)
class CotizacionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'codigo',
        'cliente',
        'fecha',
        'mostrar_total',
    )

    search_fields = (
        'codigo',
        'cliente__nombre',
        'cliente__correo',
    )

    list_filter = ('fecha',)

    ordering = ('-fecha',)

    readonly_fields = (
        'codigo',
        'cliente',
        'fecha',
        'observacion',
        'mostrar_total',
    )

    inlines = [DetalleCotizacionInline]

    list_select_related = ('cliente',)

    list_per_page = 20

    def mostrar_total(self, obj):
        return f'${obj.total:,}'.replace(',', '.')

    mostrar_total.short_description = 'Total'

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
