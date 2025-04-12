from django.utils.deprecation import MiddlewareMixin
from django.db.models import F
from Inventarios.models import Producto

class AlertasMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Obtener productos con stock bajo
        alertas_inventarios = Producto.objects.filter(cantidad__lte=F('stock_minimo'))
        # Si hay alertas en Inventarios, agregar un mensaje global
        if alertas_inventarios.exists():
            request.alerta_global = "⚠️ Hay una alerta para productos. Verificar inventario."
        else:
            request.alerta_global = None

class GlobalAdminAlertMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response
