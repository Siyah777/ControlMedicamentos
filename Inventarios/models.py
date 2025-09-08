from django.db import models
from datetime import date
from django.utils.timezone import now
from datetime import timedelta
from django.utils import timezone

class Producto(models.Model):
    CATEGORIAS = [
        ('MEDICAMENTO', 'Medicamento'),
        ('VITAMINAS', 'Vitaminas'),
        ('HIGIENE', 'Higiene'),
        ('BEBIDAS', 'Bebidas'),
        ('OTROS', 'Otros'),
        
    ]
    
    UNIDADES = [
        ('MILIGRAMOS', 'Miligramos'),
        ('MILILITROS', 'Mililitros'),
        ('UNIDAD', 'Unidad'),
        ('CAJA', 'Caja'),
        ('BLISTER', 'Blister'),
        ('BOTELLA', 'Botella')
        
    ]
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True, null=True)
    categoria = models.CharField(max_length=100, choices=CATEGORIAS, default='OTROS')
    cantidad = models.IntegerField()
    fabricante = models.CharField(max_length=255)
    presentacion = models.CharField(max_length=100)
    Dosis = models.CharField(max_length=100, default='Especificar cantidad')
    Unidad = models.CharField(max_length=100, choices=UNIDADES, default='UNIDAD')
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, default = 0)
    fecha_compra = models.DateField(default=now)
    fecha_vencimiento = models.DateField()
    porcentaje_descuento = models.DecimalField(max_digits=10, decimal_places=0, default = 0)
    observaciones = models.TextField(blank=True, null=True)
    stock_minimo = models.IntegerField(default=5)
    
    @property
    def precio_con_dolar(self):
        return f"${self.precio_unitario:,.2f}"  # Formato con separador de miles y dos decimales

    def __str__(self):
        return f"{self.nombre} - ${self.precio_con_dolar}"
    
    @property
    def tiempo_restante(self):
        """ Calcula el tiempo restante hasta la fecha de vencimiento """
        hoy = date.today()
        diferencia = (self.fecha_vencimiento - hoy).days
        return f"{diferencia} días" if diferencia > 0 else "Vencido"

    def __str__(self):
        return f"{self.nombre} - {self.fabricante}"
    
    def esta_proximo_a_vencer(self):
        """ Método que devuelve True si el producto está dentro de los próximos 30 días de vencer """
        return self.fecha_vencimiento and self.fecha_vencimiento <= timezone.now().date() + timedelta(days=30)
