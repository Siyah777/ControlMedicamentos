from django.shortcuts import render

def home(request):
    return render(request, 'home.html')  # Asegúrate de tener esta plantilla
