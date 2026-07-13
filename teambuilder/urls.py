from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.agent_catalog, name='agent_catalog'),
    
    # CAMBIA ESTA LÍNEA: Ahora Django escuchará la ruta 'builder.html'
    path('builder.html', views.guest_simulator, name='guest_simulator'),
    
    path('coleccion/', views.user_collection, name='user_collection'),
    path('recomendar/', views.automated_recommendation, name='automated_recommendation'),
    path('equipos/guardar/', views.save_team, name='save_team'),
    
    path('registro/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='teambuilder/login.html'), name='login'),
    path('logout/', views.custom_logout, name='logout'),
]