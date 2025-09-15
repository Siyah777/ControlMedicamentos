"""
URL configuration for ControlMedicamentos project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from ControlMedicamentos import views
from django.urls import path, re_path
from ControlMedicamentos.views import index
from django.urls import get_resolver, URLPattern, URLResolver
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, re_path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('Ventas/', include('Ventas.urls')),
]

# Servir imágenes y otros estáticos en desarrollo
if settings.DEBUG:
    urlpatterns += static('/images/', document_root=settings.BASE_DIR / 'frontend' / 'build' / 'images')
    urlpatterns += static('/static/', document_root=settings.BASE_DIR / 'frontend' / 'build' / 'static')

# Solo al final, capturar todas las demás rutas para React
urlpatterns += [
    re_path(r'^.*$', index),
]    
# 🔹 Llamar la función DESPUÉS de definir urlpatterns
def listar_urls():
    resolver = get_resolver()
    urls = []

    def extraer_urls(patterns, prefix=""):
        for pattern in patterns:
            if isinstance(pattern, URLPattern):  # Rutas simples
                urls.append(f"{prefix}{pattern.pattern} [name={pattern.name}]")
            elif isinstance(pattern, URLResolver):  # Agrupaciones de rutas
                extraer_urls(pattern.url_patterns, prefix + str(pattern.pattern))

    extraer_urls(resolver.url_patterns)
    return "\n".join(urls)

print(listar_urls())  # 🔹 Ahora se ejecuta después de urlpatterns



#from django.contrib import admin
#from django.urls import path, include
#from ControlMedicamentos import views
#from django.urls import get_resolver, URLPattern, URLResolver

#def listar_urls():
    #resolver = get_resolver()
    #urls = []

    #def extraer_urls(patterns, prefix=""):
        #for pattern in patterns:
            #if isinstance(pattern, URLPattern):  # Rutas simples
                #urls.append(f"{prefix}{pattern.pattern} [name={pattern.name}]")
            #elif isinstance(pattern, URLResolver):  # Agrupaciones de rutas
                #extraer_urls(pattern.url_patterns, prefix + str(pattern.pattern))

    #extraer_urls(resolver.url_patterns)
    #return "\n".join(urls)

#print(listar_urls())  # Esto imprimirá todas las URLs en la terminal

#urlpatterns = [
    #path('admin/', admin.site.urls),
    #path('Ventas/', include('Ventas.urls')),
    #path('', views.home, name='home'),
#]

