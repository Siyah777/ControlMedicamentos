import openpyxl
from django.http import HttpResponse
from django.contrib import admin
from django.contrib import messages
from .models import Producto
import datetime
from datetime import timedelta
from django.utils import timezone
from django.utils.html import format_html

admin.site.site_header = 'Control de Medicamentos'
admin.site.site_title = 'Panel de Control de Medicamentos'
admin.site.index_title = 'Bienvenido al Panel de Control'

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('id','nombre',
    'descripcion',                
    'fabricante', 
    'cantidad', 
    'categoria',
    'precio_unitario', 
    'Dosis', 
    'Unidad', 
    'fecha_compra',
    'fecha_vencimiento', 
    'tiempo_restante',
    'presentacion',
    'porcentaje_descuento',
    'observaciones',
    'stock_minimo',
    )
    
    search_fields = ('nombre', 'fabricante', 'categoria')
    list_filter = ('fabricante', 'fecha_vencimiento', 'categoria')
    ordering = ('fecha_vencimiento',)
    actions = ['exportar_excel']
    list_per_page = 10  # Limitar a 10 elementos por página
    
    def save_model(self, request, obj, form, change):
        # Después de guardar el objeto, verificamos el stock
        if obj.cantidad <= obj.stock_minimo:
            messages.warning(request, f'¡Alerta! El producto {obj.nombre} tiene un stock bajo. Solo quedan {obj.cantidad} unidades.')
        elif obj.cantidad == 0:
            messages.error(request, f'¡Error! El producto {obj.nombre} está agotado.')
        
        # Guardamos el objeto normalmente
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        queryset = super().get_queryset(request)

        # Aquí solo devolvemos todos los productos sin filtrarlos
        return queryset
    
    def changelist_view(self, request, extra_context=None):
        # Llamar al método changelist_view original
        extra_context = extra_context or {}

        # Buscar productos con stock bajo o próximos a vencer
        productos_alerta = Producto.objects.all()
        alertas = []

        for producto in productos_alerta:
            if producto.cantidad <= producto.stock_minimo:
                alertas.append(f'¡Alerta! El producto {producto.nombre} tiene un stock bajo.')
            elif producto.cantidad == 0:
                alertas.append(f'¡Error! El producto {producto.nombre} está agotado.')
            elif producto.fecha_vencimiento <= timezone.now().date() + timedelta(days=30):
                alertas.append(f'¡Alerta! El producto {producto.nombre} está próximo a vencer.')

        # Pasar las alertas a extra_context
        extra_context['alertas'] = alertas

        # Pasar las alertas a la vista
        response = super().changelist_view(request, extra_context=extra_context)

        # Mostrar las alertas en la vista de admin
        if alertas:
            for alerta in alertas:
                messages.warning(request, alerta)
        
        return response

    
    def exportar_excel(self, request, queryset=None):
        # Crear un archivo de Excel en memoria
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Inventario"

        # Agregar encabezados
        headers = ['ID',
                   'Nombre',
                   'Descripcion',
                   'Categoria',
                   'Cantidad',
                   'Fabricante',
                   'Presentacion',
                   'Dosis',
                   'Unidad',
                   'Precio Unitario',
                   'Fecha Compra',
                   'Fecha Vencimiento',
                   'Descuento',
                   'Observaciones',
                   'Stock Mínimo',
                   ]
        ws.append(headers)

        # Obtener todos los productos si no hay filtro
        productos = Producto.objects.all()

        # Agregar filas con los datos
        for producto in productos:
            ws.append([
                producto.id,
                producto.nombre,
                producto.descripcion,
                producto.categoria,
                producto.cantidad,
                producto.fabricante,
                producto.presentacion,
                producto.Dosis,
                producto.Unidad,
                producto.precio_unitario,
                producto.fecha_compra,
                producto.fecha_vencimiento,
                producto.porcentaje_descuento,
                producto.observaciones,
                producto.stock_minimo,
            ])

        # Generar nombre del archivo con fecha y hora
        fecha_hora = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        nombre_archivo = f"Inventario_{fecha_hora}.xlsx"

        # Configurar la respuesta HTTP
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = f'attachment; filename="{nombre_archivo}"'
        wb.save(response)

        return response

    exportar_excel.short_description = "Exportar Inventario a Excel"
    
    def esta_proximo_a_vencer_alert(self, obj):
        """ Muestra una alerta en el admin si el producto está próximo a vencer """
        if obj.esta_proximo_a_vencer():
            return format_html('<span style="color: red; font-weight: bold;">¡Próximo a vencer!</span>')
        return "-"
    esta_proximo_a_vencer_alert.short_description = "Estado de vencimiento"
    
    


    


    

