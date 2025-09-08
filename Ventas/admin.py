from django.contrib import admin
from .models import Venta, Item
from Inventarios.models import Producto
from django.http import HttpResponse
from django.urls import path
from django.utils.html import format_html
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from django.urls import reverse
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from django.utils import timezone
from django.contrib import messages
from django.db.models import F
from django.db.models import Q  # Para usar OR en el filtro
from datetime import timedelta
from django.utils import timezone

admin.site.site_header = 'Control de Medicamentos'
admin.site.site_title = 'Panel de Control de Medicamentos'
admin.site.index_title = 'Bienvenido al Panel de Control'

class ItemInline(admin.TabularInline):  
    model = Item
    extra = 1  
    autocomplete_fields = ['producto']
    readonly_fields = ('precio_unitario', 'porcentaje_descuento', 'calcular_subtotal')
    
@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ('id', 'fecha', 'usuario', 'calcular_total', 'descargar_factura')  # Se usa el método correcto
    readonly_fields = ('fecha', 'usuario', 'calcular_total')  # Se usa el método correcto
    inlines = [ItemInline]
    list_per_page = 10  # Limitar a 10 elementos por página
    
    def calcular_total(self, obj):
        #return obj.calcular_total()
        return "{:.2f}".format(obj.calcular_total())

    calcular_total.short_description = "Total"

    list_filter = ('fecha',)
    search_fields = ('id',)

    def descargar_factura(self, obj):
     return format_html('<a href="{}" target="_blank">Ver Factura</a>', 
                       reverse('admin:descargar_factura', args=[obj.id]))

    def get_urls(self):
        # Definimos una URL personalizada para descargar el PDF
        urls = super().get_urls()
        custom_urls = [
            path('descargar_factura/<int:venta_id>/', self.descargar_pdf_view, name='descargar_factura'),
        ]
        return custom_urls + urls

    def descargar_pdf_view(self, request, venta_id):
        venta = Venta.objects.get(id=venta_id)
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)

        # Definir márgenes
        margin_left = 50
        margin_top = 750
        line_height = 12  # Espaciado entre líneas

        # Título de la factura
        p.setFont("Helvetica-Bold", 16)
        p.drawString(margin_left, margin_top, f"Factura de Venta ID: {venta.id}")
        p.drawString(margin_left, 710, f"Vendedor: {venta.usuario.get_full_name() or venta.usuario.username}")
        # Formato de la fecha hasta los minutos
        local_time = timezone.localtime(venta.fecha)  # Convertir la fecha UTC a la zona horaria local
        formatted_date = local_time.strftime("%Y-%m-%d %H:%M")
        #formatted_date = venta.fecha.strftime("%Y-%m-%d %H:%M")
        
        p.setFont("Helvetica", 12)
        p.drawString(margin_left, margin_top - 20, f"Fecha: {formatted_date}")
        
        y_position = margin_top - 50  # Posición inicial para los detalles de los items

        # Dibujar una línea horizontal para separar el encabezado de los detalles
        p.setStrokeColor(colors.black)
        p.setLineWidth(1)
        p.line(margin_left, y_position, 550, y_position)
        
        y_position -= 20  # Espacio para la línea horizontal

        # Encabezados de las columnas para los productos
        p.setFont("Helvetica-Bold", 10)
        p.drawString(margin_left, y_position, "Producto")
        p.drawString(250, y_position, "Cantidad")
        p.drawString(350, y_position, "Precio Unitario")
        p.drawString(450, y_position, "Descuento")
        p.drawString(550, y_position, "Subtotal")
        
        # Dibujar una línea horizontal después de los encabezados
        p.line(margin_left, y_position - 5, 550, y_position - 5)
        y_position -= 20  # Espacio para la línea horizontal

        # Detalles de los productos vendidos
        p.setFont("Helvetica", 10)
        for item in venta.items.all():
            p.drawString(margin_left, y_position, item.producto.nombre)
            p.drawString(250, y_position, str(item.cantidad_vendida))
            p.drawString(350, y_position, f"{item.precio_unitario:.2f}")
            p.drawString(450, y_position, f"{item.porcentaje_descuento:}%")  # Descuento en porcentaje
            p.drawString(550, y_position, f"{item.get_subtotal():.2f}")
            
            y_position -= line_height  # Espaciado entre los productos
            
            # Verificar si llegamos al final de la página para agregar una nueva página
            if y_position < 100:
                p.showPage()  # Nueva página
                p.setFont("Helvetica", 10)
                y_position = margin_top - 60  # Restablecer la posición de Y para una nueva página
                # Redibujar encabezados en la nueva página
                p.drawString(margin_left, y_position, "Producto")
                p.drawString(250, y_position, "Cantidad")
                p.drawString(350, y_position, "Precio Unitario")
                p.drawString(450, y_position, "Descuento")
                p.drawString(550, y_position, "Subtotal")
                y_position -= 20

        # Dibujar una línea horizontal final
        p.line(margin_left, y_position - 5, 550, y_position - 5)
        
        # Total debajo del subtotal
        y_position -= 20
        p.setFont("Helvetica-Bold", 12)
        p.drawString(margin_left, y_position, f"Total: {venta.calcular_total():.2f}")
        
        p.showPage()
        p.save()

        buffer.seek(0)
        pdf = buffer.read()
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="venta_{venta.id}.pdf"'
        return response
    
    def save_model(self, request, obj, form, change):
        # Asignamos el usuario activo al guardar el modelo Venta
        if not obj.usuario:
            obj.usuario = request.user
        super().save_model(request, obj, form, change)
        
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

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        # Ejecutar la función para verificar alertas de inventarios antes de devolver el queryset
        self.check_inventario_alerts(request)
        return queryset
    
    