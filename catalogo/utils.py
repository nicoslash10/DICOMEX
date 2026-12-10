
# ----------------- Obtener Stock -----------------

def obtener_stock(producto):

	if hasattr(producto, 'inventario'):

		return producto.inventario.stock

	return 0
