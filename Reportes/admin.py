import datetime
import pandas as pd
from django.http import HttpResponse
from django.contrib import admin
from django.utils.timezone import make_naive
from .models import ReporteVenta
from Ventas.models import Venta 
from datetime import timedelta
from django.utils import timezone
from Inventarios.models import Producto
from django.db.models import F
from django.db.models import Q  # Para usar OR en el filtro
from django.contrib import messages

@admin.action(description="Exportar Reporte de Ventas a Excel")
def generar_reporte_ventas(modeladmin, request, queryset):
    """ Exporta las ventas en el rango de fechas del ReporteVenta a un archivo Excel. """
    
    for reporte in queryset:
        start_date = reporte.start_date
        end_date = reporte.end_date

        # Filtrar ventas dentro del rango de fechas
        ventas = Venta.objects.filter(fecha__range=[start_date, end_date])

        # Crear lista con los datos
        data = []
        total_general = 0  # Para sumar el total de todas las ventas

        for venta in ventas:
            total_venta = venta.calcular_total()  # Usamos el método de instancia
            data.append([venta.id, make_naive(venta.fecha), venta.usuario, total_venta])

        # Sumar todos los totales de las ventas
        total_general = sum([venta[3] for venta in data])  # Sumar la columna de "Total"

        # Convertir los datos a un DataFrame
        df = pd.DataFrame(data, columns=["ID Venta", "Fecha", "Usuario", "Total"])

        # Agregar fila con el total general al final
        total_row = ["", "TOTAL", "", total_general]
        df.loc[len(df)] = total_row

        # Nombre del archivo
        nombre_archivo = f"Reporte_Ventas_{start_date}_{end_date}.xlsx"

        # Crear la respuesta HTTP con el archivo Excel
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = f'attachment; filename="{nombre_archivo}"'

        df.to_excel(response, index=False)
        return response  # Retornar el archivo Excel

class ReporteVentaAdmin(admin.ModelAdmin):
    list_display = ("id", "start_date", "end_date", "fecha_creacion")
    actions = [generar_reporte_ventas]
    list_per_page = 10  # Limitar a 10 elementos por página
    
    def check_inventario_alerts(self, request):
        fecha_limite = timezone.now().date() + timedelta(days=30)  # Producto próximo a vencer en los próximos 30 días
        # Aquí verificamos si hay productos con cantidad <= stock_minimo en Inventarios
        productos_con_alerta =Producto.objects.filter(
            Q(cantidad__lte=F('stock_minimo')) |  # OR: Bajo stock
            Q(fecha_vencimiento__lte=fecha_limite)  # OR: Próximos a vencer
        ) 

        if productos_con_alerta.exists():
            # Si hay productos con stock bajo, mostrar un mensaje de alerta
            messages.warning(request, "¡Alerta! Hay productos con stock bajo, agotado o proximos a vencer en Inventarios.")
        else:
            # Si no hay alertas, no hacer nada
            pass
    
    def changelist_view(self, request, extra_context=None):
        # Llamar a la función de alertas antes de mostrar los resultados
        self.check_inventario_alerts(request)

        # Llamar al changelist_view original para mostrar la página de administración
        return super().changelist_view(request, extra_context=extra_context)
        
admin.site.register(ReporteVenta, ReporteVentaAdmin)


