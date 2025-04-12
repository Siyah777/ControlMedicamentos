from django import forms
from .models import Item, Producto

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['producto', 'cantidad_vendida']

def __init__(self, *args, **kwargs):
        venta_actual = kwargs.get('venta_actual', None)  # Obtener la venta actual de los kwargs
        super().__init__(*args, **kwargs)

        if venta_actual:
            # Obtener los productos que ya están en la venta actual (filtrar productos seleccionados)
            productos_usados = venta_actual.items.values_list('producto', flat=True)
            # Filtrar los productos que no están seleccionados en la venta actual
            self.fields['producto'].queryset = Producto.objects.exclude(id__in=productos_usados)