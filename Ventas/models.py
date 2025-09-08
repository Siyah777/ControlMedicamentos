from django.db import models
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.utils import timezone

class Venta(models.Model):
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    def generar_pdf(self):
        # Crear el buffer en memoria
        buffer = BytesIO()
        
        # Crear el objeto canvas para generar el PDF
        p = canvas.Canvas(buffer, pagesize=letter)
        
        local_time = self.fecha 
        formatted_date = local_time.strftime("%Y-%m-%d %H:%M")
        
        # Ajustar las coordenadas y agregar contenido, ejemplo de una factura simple
        p.drawString(100, 750, f"Factura # {self.id}")
        p.drawString(100, 730, f"Fecha: {formatted_date}")
        
        # Aquí puedes agregar más detalles de la venta, como los productos y cantidades
        y_position = 710
        for item in self.items.all():
            p.drawString(100, y_position, f"Producto: {item.producto.nombre}")
            p.drawString(300, y_position, f"Cantidad: {item.cantidad_vendida}")
            p.drawString(400, y_position, f"Subtotal: {item.get_subtotal()}")
            y_position -= 20  # Espaciado entre productos
        
        # Guardar el PDF en el buffer
        p.showPage()
        p.save()
        
        # Obtener el valor del buffer y devolverlo como una respuesta HTTP
        pdf = buffer.getvalue()
        buffer.close()
        
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="factura_{self.id}.pdf"'
        return response

    def calcular_subtotal(self):
        return sum(item.calcular_subtotal() for item in self.items.all())

    def calcular_total(self):
        return sum(item.calcular_total() for item in self.items.all())

class Item(models.Model):
    venta = models.ForeignKey(Venta, related_name="items", on_delete=models.CASCADE)
    producto = models.ForeignKey('Inventarios.Producto', on_delete=models.CASCADE)
    cantidad_vendida = models.IntegerField(null=True, blank=True, default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, default = 0)
    porcentaje_descuento = models.DecimalField(max_digits=10, decimal_places=0, default = 0)
    
    def save(self, *args, **kwargs):
        if self.producto:  
            self.precio_unitario = self.producto.precio_unitario  # Asigna el precio del producto seleccionado
            self.porcentaje_descuento = self.producto.porcentaje_descuento #asigna el descuento del producto seleccionado
            descuento = self.porcentaje_descuento/100
        self.subtotal = self.precio_unitario * self.cantidad_vendida *(1-descuento) # Calcula el subtotal
        
        # Actualizar el inventario restando la cantidad vendida
        if self.producto:
            self.producto.cantidad -= self.cantidad_vendida
            self.producto.save()  # Guarda los cambios en el producto
            
        super().save(*args, **kwargs)  # Guarda el objeto

    def __str__(self):
        descuento = self.porcentaje_descuento/100
        return f"{self.producto.nombre} - {self.cantidad_vendida} x {self.precio_unitario} x {1-descuento}"
    
    def calcular_subtotal(self):
        descuento = self.porcentaje_descuento/100
        return round((self.cantidad_vendida or 0) * (self.precio_unitario or 0) * (1-descuento or 0),2)

    def calcular_total(self):
        return self.calcular_subtotal()

    def get_subtotal(self):
        return round(self.calcular_subtotal(), 2)
    get_subtotal.short_description = "Subtotal"

    def get_total(self):
        return self.calcular_total()
    get_total.short_description = "Total"


