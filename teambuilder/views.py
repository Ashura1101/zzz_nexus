from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login, logout as auth_logout
from .models import Agent, UserCharacter
from .utils import get_best_teams

# Vista de Registro
def register(request):
    if request.user.is_authenticated:
        return redirect('agent_catalog')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f"¡Registro exitoso! Bienvenido, {user.username}.")
            return redirect('agent_catalog')
    else:
        form = UserCreationForm()
    return render(request, 'teambuilder/register.html', {'form': form})

# Vista de Logout personalizada
def custom_logout(request):
    auth_logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('agent_catalog')


# Vista 1: Catálogo Público
def agent_catalog(request):
    agents = Agent.objects.select_related('faction', 'attribute', 'specialty').all()
    return render(request, 'teambuilder/catalog.html', {'agents': agents})

# Vista 2: Simulador para Invitados
def guest_simulator(request):
    if request.method == 'POST':
        selected_ids = request.POST.getlist('agents')
        if len(selected_ids) == 3:
            selected_agents = Agent.objects.filter(id__in=selected_ids).select_related('faction', 'attribute', 'specialty')
            teams = get_best_teams(selected_agents, top_n=1)
            return render(request, 'teambuilder/report.html', {'teams': teams})
        else:
            messages.error(request, "Por favor, selecciona exactamente 3 agentes.")
            
    agents = Agent.objects.select_related('faction', 'attribute', 'specialty').all()
    return render(request, 'teambuilder/builder.html', {'agents': agents})

# Vista 3: Colección del Usuario Registrado
@login_required
def user_collection(request):
    if request.method == 'POST':
        owned_ids = request.POST.getlist('owned_agents')
        
        # 1. Ponemos en False todos los personajes del usuario actual para resetear
        UserCharacter.objects.filter(user=request.user).update(owned=False)
        
        # 2. Activamos como 'owned=True' únicamente los IDs que el usuario marcó en el formulario
        for agent_id in owned_ids:
            UserCharacter.objects.update_or_create(
                user=request.user, agent_id=agent_id, defaults={'owned': True}
            )
        messages.success(request, "Colección actualizada con éxito.")
        return redirect('user_collection')

    # Pasamos TODOS los agentes del juego para que aparezcan en la lista de opciones
    agents = Agent.objects.select_related('faction', 'attribute', 'specialty').all()
    
    # Extraemos una lista limpia de IDs de los agentes que ya son del usuario (ej: [1, 3, 4])
    user_chars = UserCharacter.objects.filter(user=request.user, owned=True).values_list('agent_id', flat=True)
    
    return render(request, 'teambuilder/collection.html', {
        'agents': agents, 
        'user_chars': user_chars
    })

# Vista 4: Generador de Equipos Automatizado
@login_required
def automated_recommendation(request):
    owned_agents_ids = UserCharacter.objects.filter(user=request.user, owned=True).values_list('agent_id', flat=True)
    my_agents = Agent.objects.filter(id__in=owned_agents_ids).select_related('faction', 'attribute', 'specialty')

    if my_agents.count() < 3:
        messages.warning(request, "Necesitas al menos 3 agentes en tu colección para generar equipos.")
        return render(request, 'teambuilder/recommendations.html', {'teams': []})

    teams = get_best_teams(my_agents, top_n=5)
    return render(request, 'teambuilder/recommendations.html', {'teams': teams})