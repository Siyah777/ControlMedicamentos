from django.shortcuts import render
from django.http import HttpResponse
from .forms import FechaIntervaloForm
from Ventas.models import Venta 
from Reportes.models import ReporteVenta
from openpyxl import Workbook
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter
from decimal import Decimal
from django.utils.timezone import now

def generar_reporte(request):
    if request.method == 'POST':
        form = FechaIntervaloForm(request.POST)
        if form.is_valid():
            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']

            # Filtrar ventas en el intervalo de fechas
            ventas = Venta.objects.filter(fecha__range=[start_date, end_date])

            # Crear un reporte en el modelo ReporteVenta
            reporte = ReporteVenta.objects.create(start_date=start_date, end_date=end_date)

            # Crear un archivo Excel
            wb = Workbook()
            ws = wb.active
            ws.title = "Reporte de Ventas"

            # Establecer los encabezados de las columnas
            encabezados = [
                'Venta ID', 'Nombre del Producto', 'Cantidad', 'Precio Unitario', 'Descuento', 
                'Subtotal', 'Total'
            ]
            ws.append(encabezados)

            # Inicializar variables para calcular el total acumulado
            total_acumulado = Decimal(0)

            # Llenar los datos de las ventas
            for venta in ventas:
                for item in venta.items.all():  # Suponiendo que cada venta tiene items
                    subtotal = item.cantidad * item.precio_unitario - item.descuento
                    total = subtotal  # Puedes agregar más lógica si tienes impuestos u otros cálculos
                    total_acumulado += total

                    ws.append([
                        venta.id,
                        item.producto.nombre,
                        item.cantidad,
                        item.precio_unitario,
                        item.descuento,
                        subtotal,
                        total
                    ])

            # Añadir la fila de totales
            ws.append(['', '', '', '', '', 'Total', total_acumulado])

            # Formato de celdas
            for col in range(1, 8):  # De la columna A a la G
                col_letter = get_column_letter(col)
                ws[col_letter + '1'].alignment = Alignment(horizontal='center', vertical='center')

            # Configurar el archivo de respuesta para Excel
            response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = f'attachment; filename="reporte_ventas_{reporte.id}.xlsx"'
            wb.save(response)

            return response
    else:
        form = FechaIntervaloForm()

    return render(request, 'reportes/generar_reporte.html', {'form': form})

def reporte_ventas(request):
    fecha_inicio = request.GET.get("fecha_inicio", now().date())
    fecha_fin = request.GET.get("fecha_fin", now().date())

    ventas = Venta.objects.filter(fecha__range=[fecha_inicio, fecha_fin])

    total_ventas = sum(venta.total for venta in ventas)

    context = {
        "ventas": ventas,
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "total_ventas": total_ventas,
    }
    return render(request, "Reportes/reporte_ventas.html", context)