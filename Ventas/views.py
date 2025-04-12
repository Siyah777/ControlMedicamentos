from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.http import JsonResponse, HttpResponse
from django.template.loader import render_to_string
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from Inventarios.models import Producto
from .models import Venta, Item
from django.core.mail import EmailMessage

def agregar_venta(request):
    productos = Producto.objects.all()  # Obtener todos los productos
    venta = None
    
    if request.method == "POST":
        venta = Venta(usuario=request.user)
        venta.save()
    
    # Procesar los productos que se han agregado a la venta
        for key, value in request.POST.items():
            if key.startswith('producto_'):  # Asegurarse de que es un producto en el formulario
                producto_id = value
                cantidad_vendida = request.POST.get(f'cantidad_{producto_id}')
                
                # Verificar si el producto ya ha sido seleccionado
                if Item.objects.filter(venta=venta, producto_id=producto_id).exists():
                    # Si ya existe, no lo agregamos
                    continue
                
                # Crear un item para la venta
                producto = get_object_or_404(Producto, id=producto_id)
                item = Item(venta=venta, producto=producto, cantidad_vendida=cantidad_vendida)
                item.save()

        # Redirigir a la página de confirmación o detalle
        return redirect('ventas:venta_confirmada', venta_id=venta.id)

    return render(request, "agregar_venta.html", {"productos": productos, "venta": venta})
    

def obtener_precio(request):
    producto_id = request.GET.get('id', None)
    if producto_id:
        producto = get_object_or_404(Producto, id=producto_id)
        return JsonResponse({'precio_unitario': producto.precio_unitario})
    return JsonResponse({'error': 'ID de producto no proporcionado'}, status=400)

