from django.db import models

class ReporteVenta(models.Model):
    id = models.AutoField(primary_key=True)
    start_date = models.DateField()
    end_date = models.DateField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)  # Fecha de creación del reporte

    def __str__(self):
        return f"Reporte de Ventas {self.start_date} - {self.end_date}"

    class Meta:
        verbose_name = 'Reporte de Venta'
        verbose_name_plural = 'Reportes de Ventas'
