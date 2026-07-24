from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from .models import Agent, UserCharacter, Team
from .utils import get_best_teams
from .utils import get_best_teams
from .models import Team

# ==========================================
# AUTHENTICATION VIEWS
# ==========================================

def register(request):
    if request.user.is_authenticated:
        return redirect('agent_catalog')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f"¡Registro exitoso! Bienvenido, {user.username}.")
            return redirect('agent_catalog')
    else:
        form = UserCreationForm()
    return render(request, 'teambuilder/register.html', {'form': form})


def custom_logout(request):
    auth_logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('agent_catalog')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('agent_catalog')

    if request.method == 'POST':
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Si el usuario escribió un correo, buscamos su nombre de usuario real
        username = username_or_email
        if '@' in username_or_email:
            try:
                user_found = User.objects.get(email__iexact=username_or_email)
                username = user_found.username
            except User.DoesNotExist:
                username = username_or_email

        # Autenticación
        user = authenticate(request, username=username, password=password)

        if user is not None:
            auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f"¡Bienvenido de nuevo, {user.username}!")
            return redirect('agent_catalog')
        else:
            messages.error(request, "Usuario/correo o contraseña incorrectos.")

    return render(request, 'teambuilder/login.html')


# ==========================================
# CORE APPLICATION VIEWS
# ==========================================

# Vista 1: Catálogo Público + Gestión de Inventario Unificada
def agent_catalog(request):
    # Si el usuario quiere guardar cambios en su inventario desde el catálogo
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "Debes iniciar sesión para gestionar tu colección.")
            return redirect('login')

        # Obtenemos los IDs marcados en el catálogo como strings, los pasamos a enteros
        incoming_ids = set(map(int, request.POST.getlist('owned_agents')))
        
        # Obtenemos los IDs que ya estaban guardados como poseídos en la base de datos
        current_owned_ids = set(
            UserCharacter.objects.filter(user=request.user, owned=True)
            .values_list('agent_id', flat=True)
        )
        
        # Algoritmo de Diferencias (Delta): Evita el borrado masivo
        to_add = incoming_ids - current_owned_ids     # IDs nuevos a activar
        to_remove = current_owned_ids - incoming_ids  # IDs viejos a desactivar
        
        # 1. Procesar nuevas adquisiciones
        for agent_id in to_add:
            UserCharacter.objects.update_or_create(
                user=request.user, agent_id=agent_id, defaults={'owned': True}
            )
            
        # 2. Desactivar los que fueron desmarcados
        if to_remove:
            UserCharacter.objects.filter(user=request.user, agent_id__in=to_remove).update(owned=False)
            
        messages.success(request, "¡Inventario actualizado desde el catálogo!")
        return redirect('agent_catalog')

    # --- Lógica para peticiones GET ---
    agents = Agent.objects.select_related('faction', 'attribute', 'specialty').all()
    user_chars = []
    
    # Si está logueado, pasamos la lista de IDs que posee para que el template ilumine sus tarjetas
    if request.user.is_authenticated:
        user_chars = UserCharacter.objects.filter(user=request.user, owned=True).values_list('agent_id', flat=True)
        
    return render(request, 'teambuilder/catalog.html', {
        'agents': agents,
        'user_chars': user_chars
    })


# Vista 2: Mi Colección (Evolucionada a "Vitrina Personal")
@login_required
def user_collection(request):
    # 1. Obtenemos únicamente los agentes que el usuario ya posee
    owned_agents_ids = UserCharacter.objects.filter(user=request.user, owned=True).values_list('agent_id', flat=True)
    my_agents = Agent.objects.filter(id__in=owned_agents_ids).select_related('faction', 'attribute', 'specialty')
    
    # 2. Obtenemos los equipos que ha guardado el usuario (Optimizado)
    saved_teams = Team.objects.filter(user=request.user).prefetch_related('agents__faction', 'agents__attribute', 'agents__specialty').order_by('-created_at')

    # Enviamos personajes y escuadrones al contexto
    return render(request, 'teambuilder/collection.html', {
        'my_agents': my_agents,
        'total_owned': my_agents.count(),
        'saved_teams': saved_teams
    })


# Vista 3: Simulador Manual para Invitados y Registrados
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


# Vista 4: Recomendador de Equipos Inteligente
@login_required
def automated_recommendation(request):
    owned_agents_ids = UserCharacter.objects.filter(user=request.user, owned=True).values_list('agent_id', flat=True)
    my_agents = Agent.objects.filter(id__in=owned_agents_ids).select_related('faction', 'attribute', 'specialty')

    if my_agents.count() < 3:
        messages.warning(request, "Necesitas al menos 3 agentes en tu colección para generar equipos.")
        return render(request, 'teambuilder/recommendations.html', {'teams': []})

    # ── NUEVO: leer filtros del formulario ──────────────────────────────────
    required_attribute = request.GET.get('attribute', '') or None
    required_specialty = request.GET.get('specialty', '') or None
    required_rank      = request.GET.get('rank', '') or None

    # Filtro de rareza: se aplica al queryset ANTES de combinar
    if required_rank:
        my_agents = my_agents.filter(rank=required_rank)

    # Pasar los filtros de atributo y especialidad al motor
    teams = get_best_teams(
        my_agents,
        top_n=5,
        required_attribute=required_attribute,
        required_specialty=required_specialty,
    )

    # Construir listas para poblar los dropdowns en el template
    from .models import Attribute, Specialty
    all_attributes = Attribute.objects.order_by('name')
    all_specialties = Specialty.objects.order_by('name')
    # ───────────────────────────────────────────────────────────────────────

    return render(request, 'teambuilder/recommendations.html', {
        'teams': teams,
        # nuevas claves de contexto para el template
        'all_attributes': all_attributes,
        'all_specialties': all_specialties,
        'active_attribute': required_attribute or '',
        'active_specialty': required_specialty or '',
        'active_rank': required_rank or '',
    })

    teams = get_best_teams(my_agents, top_n=5)
    return render(request, 'teambuilder/recommendations.html', {'teams': teams})

    # ==========================================
# TEAM MANAGEMENT VIEWS
# ==========================================

@login_required
def save_team(request):
    if request.method == 'POST':
        agent_ids = request.POST.getlist('agent_ids')
        custom_name = request.POST.get('team_name', '').strip()
        
        # Detectar el origen de la petición para saber a dónde redirigir en caso de error o éxito
        next_url = request.META.get('HTTP_REFERER', 'automated_recommendation')

        if len(agent_ids) != 3:
            messages.error(request, "Error: Un equipo debe estar compuesto por exactamente 3 agentes.")
            return redirect(next_url)

        try:
            agent_ids = [int(aid) for aid in agent_ids]
            agents = Agent.objects.filter(id__in=agent_ids)

            if agents.count() != 3:
                messages.error(request, "Error: Uno o más agentes seleccionados no son válidos.")
                return redirect(next_url)

            if not custom_name:
                names_list = [agent.name for agent in agents]
                custom_name = f"Squad: {' / '.join(names_list)}"

            new_team = Team.objects.create(
                user=request.user,
                name=custom_name
            )
            new_team.agents.set(agents)

            messages.success(request, f"¡Equipo '{custom_name}' guardado correctamente en tu vitrina!")
        except ValueError:
            messages.error(request, "Error con los datos de los agentes proporcionados.")
        except Exception as e:
            messages.error(request, f"Ocurrió un error inesperado al guardar el equipo: {e}")

        # Redirige dinámicamente a la página desde la cual se presionó el botón
        return redirect(next_url)

    return redirect('automated_recommendation')

@login_required
def delete_saved_team(request, team_id):
    if request.method == 'POST':
        # 1. Buscamos el equipo por su ID
        team = get_object_or_404(Team, id=team_id)
        
        # 2. Verificamos que el equipo pertenezca al usuario actual (o que sea admin)
        if team.user == request.user or request.user.is_staff:
            team_name = team.name
            team.delete()
            messages.success(request, f'El escuadrón "{team_name}" ha sido eliminado.')
        else:
            messages.error(request, 'No tienes permiso para eliminar este escuadrón.')
            
    # Redirigimos usando el nombre correcto de tu URL ('user_collection')
    return redirect('user_collection')