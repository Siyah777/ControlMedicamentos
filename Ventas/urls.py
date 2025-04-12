from django.urls import path
from . import views

app_name = 'Ventas'

urlpatterns = [
    path('agregar_venta/', views.agregar_venta, name='agregar_venta'),
    path('obtener_precio/', views.obtener_precio, name='obtener_precio'),
]

