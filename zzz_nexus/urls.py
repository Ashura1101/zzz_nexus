from django.contrib import admin
from django.urls import path, include  # <-- Aquí importamos include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('teambuilder.urls')),  # <-- Esto conecta tu app teambuilder
]  

# ESTO ES CRUCIAL: Conecta la carpeta media con el servidor de desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)