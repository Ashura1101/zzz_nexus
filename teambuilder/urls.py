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
    path('login/', views.login_view, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('verificar-codigo/', views.verify_otp, name='verify_otp'),
    path('team/delete/<int:team_id>/', views.delete_saved_team, name='delete_saved_team'),
]