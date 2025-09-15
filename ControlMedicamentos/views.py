from django.shortcuts import render

#def home(request):
    #return render(request, 'home.html')  # Asegúrate de tener esta plantilla

def index(request):
    return render(request, "index.html")  # React genera index.html en build/
