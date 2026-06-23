from django.urls import path
from . import views

urlpatterns = [
    path('', views.agent_catalog, name='agent_catalog'),
    path('simulador/', views.guest_simulator, name='guest_simulator'),
    path('coleccion/', views.user_collection, name='user_collection'),
    path('recomendar/', views.automated_recommendation, name='automated_recommendation'),
]