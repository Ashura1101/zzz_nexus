from django.contrib import admin
from django.urls import path, include  # <-- Aquí importamos include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('teambuilder.urls')),  # <-- Esto conecta tu app teambuilder
]  