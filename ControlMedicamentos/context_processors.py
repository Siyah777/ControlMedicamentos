from Inventarios.models import Producto
from django.db.models import F

def alertas(request):
    # Obtener productos con stock bajo
    alertas_inventarios = Producto.objects.filter(cantidad__lte=F('stock_minimo'))
    
    # Si hay alertas, enviarlas al contexto de la plantilla
    return {
        'alerta_global': "⚠️ Hay una alerta para productos. Verificar inventario." if alertas_inventarios.exists() else None
    }
