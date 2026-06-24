# 📘 Documentación Completa del Proyecto: **ZZZ Smart Squad Builder & Synergy Recommender**

## Índice
1. [Visión General](#1-visión-general)
2. [Stack Tecnológico](#2-stack-tecnológico)
3. [Estructura del Proyecto (Árbol ASCII)](#3-estructura-del-proyecto-árbol-ascii)
4. [Modelo de Datos](#4-modelo-de-datos)
5. [Sistema de Rutas (URLs)](#5-sistema-de-rutas-urls)
6. [Vistas (Views)](#6-vistas-views)
7. [Motor de Sinergias (Utils)](#7-motor-de-sinergias-utils)
8. [Templates (Plantillas)](#8-templates-plantillas)
9. [Fixtures (Datos Semilla)](#9-fixtures-datos-semilla)
10. [Flujo de Datos Completo](#10-flujo-de-datos-completo)
11. [Configuración del Entorno](#11-configuración-del-entorno)
12. [Posibles Mejoras y Roadmap](#12-posibles-mejoras-y-roadmap)

---

## 1. Visión General

**ZZZ Smart Squad Builder** es una aplicación web construida con Django que automatiza la construcción de equipos óptimos para el videojuego *Zenless Zone Zero* (HoYoverse). Resuelve un problema real del endgame del juego: encontrar la mejor combinación de 3 agentes maximizando sinergias pasivas y balance de roles.

### Funcionalidades Clave:

| Funcionalidad | Usuario | Descripción |
|---|---|---|
| **Catálogo Público** | Invitado / Registrado | Lista global de todos los agentes del juego con su información |
| **Simulador Manual** | Invitado / Registrado | Seleccionar 3 agentes y evaluar su sinergia en tiempo real |
| **Gestión de Colección** | Registrado | Marcar qué agentes posee el usuario en su cuenta |
| **Recomendador Automático** | Registrado | Genera Top 5 mejores equipos basados en la colección del usuario |
| **Autenticación** | Registrado | Registro, inicio/cierre de sesión |

---

## 2. Stack Tecnológico

| Componente | Tecnología | Versión |
|---|---|---|
| **Backend Framework** | Django | 5.2.15 |
| **Lenguaje** | Python | 3.x |
| **Base de Datos** | SQLite3 (desarrollo) / PostgreSQL (producción) | — |
| **Motor de Templates** | Django Template Engine (DTT) | — |
| **CSS** | Bootstrap 5 vía CDN (planeado) | 5.x |
| **Lógica de Combinaciones** | `itertools.combinations` | — |
| **ORM** | Django ORM nativo | — |
| **Auth** | `django.contrib.auth` | — |

---

## 3. Estructura del Proyecto (Árbol ASCII)

```
ZZZ_NEXUS/                                    # 📁 Raíz del proyecto Django
│
├── manage.py                                 # ⚙️ Punto de entrada (CLI management)
│
├── requirements.txt                          # 📦 Dependencias del proyecto
│
├── .gitignore                                # 🙈 Archivos ignorados por Git
│
├── db.sqlite3                                # 🗄️ Base de datos local (SQLite)
│
├── DOCUMENTACION_PROYECTO.md                 # 📄 Este documento
│
├── static/                                   # 🎨 Archivos estáticos (CSS, JS, imágenes)
│   └── [...]                                 #   (pendiente de crear)
│
├── zzz_nexus/                                # 📁 Configuración principal del proyecto
│   ├── __init__.py                           #   📄 Marca el directorio como paquete Python
│   ├── settings.py                           #   ⚙️ Configuración global del proyecto
│   │   # - INSTALLED_APPS
│   │   # - DATABASES (SQLite3)
│   │   # - TEMPLATES (DIRS + APP_DIRS)
│   │   # - STATICFILES_DIRS
│   │   # - LOGIN_URL / LOGIN_REDIRECT_URL
│   │   # - AUTH_PASSWORD_VALIDATORS
│   │
│   ├── urls.py                              #   🧭 Router principal de URLs
│   │   # - admin/          → Django Admin
│   │   # - '' (raíz)      → teambuilder.urls
│   │
│   ├── wsgi.py                              #   🌐 Entrypoint WSGI para producción
│   ├── asgi.py                              #   🌐 Entrypoint ASGI (canales/WebSockets)
│   └── __init__.py
│
└── teambuilder/                              # 📁 Aplicación Django (el núcleo del proyecto)
    ├── __init__.py
    │
    ├── apps.py                              #   📄 Configuración de la app (TeambuilderConfig)
    │
    ├── models.py                            #   🗄️ Modelos de datos (5 clases)
    │   # - Faction          → Facción del juego
    │   # - Attribute        → Atributo elemental
    │   # - Specialty        → Especialidad/rol
    │   # - Agent            → Agente jugable
    │   # - UserCharacter    → Colección del usuario (M2M User-Agent)
    │   # - Team             → Equipos guardados por el usuario
    │
    ├── views.py                             #   👁️ Controladores (5 vistas + auth)
    │   # - register()       → Registro de usuario
    │   # - custom_logout()  → Cierre de sesión
    │   # - agent_catalog()  → Catálogo público de agentes
    │   # - guest_simulator()→ Simulador manual (invitados)
    │   # - user_collection()→ Gestión de colección (registrados)
    │   # - automated_recommendation() → Recomendador automático (registrados)
    │
    ├── urls.py                              #   🧭 URLs específicas de la app (7 rutas)
    │
    ├── utils.py                             #   🧠 Motor de sinergias (lógica core)
    │   # - get_best_teams() → Algoritmo de puntuación de equipos
    │
    ├── admin.py                             #   🔧 Configuración del panel admin (vacío/base)
    ├── tests.py                             #   🧪 Tests unitarios (pendiente)
    │
    ├── migrations/                          #   📁 Migraciones de base de datos
    │   ├── __init__.py
    │   └── 0001_initial.py                  #   🏗️ Migración inicial (crea todas las tablas)
    │
    ├── fixtures/                            #   📁 Datos de prueba/semilla
    │   └── zzz_fixtures.json                #   🌱 6 agentes, 5 atributos, 5 especialidades, 3 facciones
    │
    └── templates/                           #   📁 Plantillas HTML
        └── teambuilder/                     #   (namespaced bajo la app)
            ├── builder.html                 #     🛠️ Simulador manual (checkboxes)
            ├── catalog.html                 #     📋 Catálogo público de agentes
            ├── collection.html              #     📦 Gestión de colección personal
            ├── login.html                   #     🔑 Inicio de sesión
            ├── recommendations.html         #     🏆 Recomendaciones automáticas (Top 5)
            ├── register.html                #     ✍️ Registro de usuario
            └── report.html                  #     📊 Reporte de simulación manual
```

---

## 4. Modelo de Datos

### Diagrama de Relaciones (Texto)

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Faction    │     │  Attribute   │     │  Specialty   │
├──────────────┤     ├──────────────┤     ├──────────────┤
│ id (PK)      │     │ id (PK)      │     │ id (PK)      │
│ name (unique)│     │ name (unique)│     │ name (unique)│
│ description  │     └──────┬───────┘     └──────┬───────┘
└──────┬───────┘            │                    │
       │                    │                    │
       │  FK_faction        │  FK_attribute      │  FK_specialty
       ▼                    ▼                    ▼
┌─────────────────────────────────────────────────────────────┐
│                         Agent                                │
├─────────────────────────────────────────────────────────────┤
│ id (PK)                                                      │
│ name (CharField)                                             │
│ rank (CharField 'S'/'A')                                     │
│ faction_id (FK → Faction)                                    │
│ attribute_id (FK → Attribute)                                │
│ specialty_id (FK → Specialty)                                │
│ image_url (URLField, blank)                                  │
└──────┬──────────────────────────────────────────────────────┘
       │
       │  FK_agent
       ▼
┌──────────────────────────────────┐
│         UserCharacter            │  ← Tabla intermedia (colección)
├──────────────────────────────────┤
│ id (PK)                          │
│ user_id (FK → auth.User)         │
│ agent_id (FK → Agent)            │
│ owned (BooleanField)             │
│ ═══════════════════════════════  │
│ unique_together: (user, agent)   │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│             Team                 │  ← Equipos guardados
├──────────────────────────────────┤
│ id (PK)                          │
│ user_id (FK → auth.User)         │
│ name (CharField)                 │
│ created_at (DateTimeField)       │
└──────────┬───────────────────────┘
           │
           │  M2M directa (tabla intermedia automática)
           ▼
┌──────────────────────────────────┐
│             Agent                │  (relación many-to-many)
└──────────────────────────────────┘
```

### Detalle de Cada Modelo

#### `Faction`
- **Propósito**: Representa las facciones del juego (Cunning Hares, Belobog, Victoria Housekeeping, etc.)
- **Campos**:
  - `name`: Nombre único de la facción (ej. "Cunning Hares")
  - `description`: Texto descriptivo opcional

#### `Attribute`
- **Propósito**: Representa los elementos/atributos (Fire, Electric, Ice, Physical, Ether)
- **Campos**:
  - `name`: Nombre único del atributo (ej. "Fire")

#### `Specialty`
- **Propósito**: Representa los roles/especialidades (Attack, Stun, Anomaly, Support, Defense)
- **Campos**:
  - `name`: Nombre único de la especialidad (ej. "Stun")

#### `Agent`
- **Propósito**: Modelo principal. Representa un agente jugable del juego.
- **Campos**:
  - `name`: Nombre del agente (ej. "Anby Demara")
  - `rank`: Rareza (`S` o `A`)
  - `faction`: FK a `Faction` (cada agente pertenece a UNA facción)
  - `attribute`: FK a `Attribute` (cada agente tiene UN atributo)
  - `specialty`: FK a `Specialty` (cada agente tiene UN rol)
  - `image_url`: URL opcional para imagen del agente

#### `UserCharacter`
- **Propósito**: Tabla intermedia que relaciona usuarios con agentes (colección personal). Reemplaza a `UserAgent` del diseño original.
- **Campos**:
  - `user`: FK a `auth.User` de Django
  - `agent`: FK a `Agent`
  - `owned`: Booleano que indica si el usuario posee al agente
- **Restricción**: `unique_together` = `(user, agent)` — un usuario no puede tener duplicados

#### `Team`
- **Propósito**: Equipos guardados por el usuario.
- **Campos**:
  - `user`: FK a `auth.User`
  - `name`: Nombre del equipo (libre)
  - `agents`: M2M directa a `Agent` (hasta 3 agentes por equipo)
  - `created_at`: Fecha de creación (auto)

---

## 5. Sistema de Rutas (URLs)

### `zzz_nexus/urls.py` (Router Principal)
```python
urlpatterns = [
    path('admin/', admin.site.urls),           # → Panel admin: /admin/
    path('', include('teambuilder.urls')),     # → Todo lo demás: teambuilder
]
```

### `teambuilder/urls.py` (Router de la App)

| Ruta | Nombre | Vista | Métodos | Acceso |
|---|---|---|---|---|
| `/` | `agent_catalog` | `agent_catalog` | GET | Público |
| `/simulador/` | `guest_simulator` | `guest_simulator` | GET, POST | Público |
| `/coleccion/` | `user_collection` | `user_collection` | GET, POST | Registrado (`@login_required`) |
| `/recomendar/` | `automated_recommendation` | `automated_recommendation` | GET | Registrado (`@login_required`) |
| `/registro/` | `register` | `register` | GET, POST | Público |
| `/login/` | `login` | `auth_views.LoginView` | GET, POST | Público |
| `/logout/` | `logout` | `custom_logout` | GET | Público |

---

## 6. Vistas (Views)

### `register(request)` — Registro de Usuario
- **Métodos**: GET (muestra formulario), POST (procesa registro)
- **Comportamiento**:
  - Si el usuario ya está autenticado → redirige a `agent_catalog`
  - Usa `UserCreationForm` de Django
  - Tras registro exitoso → inicia sesión automáticamente y redirige al catálogo
- **Plantilla**: `teambuilder/register.html`

### `custom_logout(request)` — Cierre de Sesión
- **Comportamiento**: Cierra sesión, muestra mensaje informativo, redirige al catálogo

### `agent_catalog(request)` — Catálogo Público
- **Métodos**: GET
- **Lógica**: Obtiene TODOS los agentes con `select_related` (faction, attribute, specialty) para optimizar queries
- **Plantilla**: `teambuilder/catalog.html`
- **Contexto**: `{'agents': agents}`

### `guest_simulator(request)` — Simulador Manual (Invitados + Registrados)
- **Métodos**: GET (muestra checkboxes), POST (procesa selección)
- **Validación**: Deben seleccionarse exactamente 3 agentes
- **Lógica POST**:
  1. Toma los 3 IDs del formulario
  2. Obtiene los objetos `Agent` con `select_related`
  3. Llama a `get_best_teams(agents, top_n=1)` (solo devuelve 1 equipo)
  4. Renderiza el reporte
- **Plantillas**: `teambuilder/builder.html` (GET), `teambuilder/report.html` (POST)

### `user_collection(request)` — Gestión de Colección
- **Decorador**: `@login_required`
- **Métodos**: GET (muestra checkboxes con estado actual), POST (guarda cambios)
- **Lógica POST**:
  1. Toma los IDs de `owned_agents` del formulario
  2. Primero pone `owned=False` para TODOS los registros del usuario
  3. Luego crea/actualiza con `owned=True` solo los marcados
  - *Nota: Estrategia "borrar y reescribir" → segura pero poco óptima para grandes volúmenes*
- **Plantilla**: `teambuilder/collection.html`
- **Contexto**: `{'agents': agents, 'user_chars': user_chars}` (lista plana de IDs owned)

### `automated_recommendation(request)` — Recomendador Automático
- **Decorador**: `@login_required`
- **Métodos**: GET
- **Lógica**:
  1. Obtiene IDs de agentes que el usuario posee (`owned=True`)
  2. Obtiene los objetos `Agent` con `select_related`
  3. Si tiene < 3 agentes → muestra advertencia
  4. Si tiene ≥ 3 → llama a `get_best_teams(agents, top_n=5)` (Top 5)
- **Plantilla**: `teambuilder/recommendations.html`
- **Contexto**: `{'teams': teams}`

---

## 7. Motor de Sinergias (`utils.py`)

### Función: `get_best_teams(available_agents, top_n=5)`

Es el núcleo lógico de toda la aplicación. Implementa el algoritmo de puntuación de equipos.

#### Algoritmo paso a paso:

```
1. ENTRADA: Lista/QuerySet de objetos Agent (mínimo 3)
2. GENERAR: itertools.combinations(agents, 3)
   → Produce todas las combinaciones posibles de 3 agentes
   
3. POR CADA COMBINACIÓN (a1, a2, a3):

   3.1. EVALUAR SINERGIA PASIVA (por agente):
        ¿El agente tiene al menos 1 aliado con la MISMA facción O el MISMO atributo?
        
        synergy(a1) = (a1.faction == a2.faction OR a1.faction == a3.faction
                      OR a1.attribute == a2.attribute OR a1.attribute == a3.attribute)
        synergy(a2) = (análogo)
        synergy(a3) = (análogo)
        
        synergy_score = sum(10 por cada synergy activa)  → max 30 pts
        
   3.2. EVALUAR BALANCE DE ROL:
        ¿Hay al menos 1 "Attack" Y al menos 1 "Stun" en el trío?
        
        role_balance_active = ("Attack" in specialties AND "Stun" in specialties)
        role_score = 5 si activo, 0 si inactivo
        
   3.3. PUNTAJE TOTAL:
        total_score = synergy_score + role_score  → max 35 pts

4. ORDENAR: Todos los equipos evaluados por total_score DESCENDENTE

5. OUTPUT: Top N equipos (lista de diccionarios)
```

#### Estructura del Output:
```python
[
  {
    'agents': [Agent, Agent, Agent],          # Los 3 objetos Agent
    'synergies_active': [True, False, True],   # Estado de cada sinergia
    'role_balance_active': True,               # ¿Hay Attack + Stun?
    'total_score': 25                           # Puntaje total (max 35)
  },
  ...
]
```

#### Sistema de Puntuación (Resumen):

| Criterio | Puntaje Máximo | Condición |
|---|---|---|
| Sinergia Pasiva | 30 pts (10 c/u) | Aliado comparte facción O atributo |
| Balance de Rol | 5 pts | Al menos 1 Attack + 1 Stun |
| **Total** | **35 pts** | |

---

## 8. Templates (Plantillas)

Cada template es HTML plano con sintaxis Django Template Language (DTL). Actualmente usan CSS básico sin framework (pendiente Bootstrap 5).

### `builder.html` — Simulador Manual
- **Propósito**: Formulario con checkboxes para seleccionar 3 agentes
- **Elementos clave**:
  - Form con `{% csrf_token %}`
  - Checkboxes con `name="agents"` y `value="{{ agent.id }}"`
  - Botón "Generar Equipo"

### `catalog.html` — Catálogo Público
- **Propósito**: Lista simple de todos los agentes con su facción
- **Elementos clave**:
  - Bucle `{% for agent in agents %}`
  - Muestra `agent.name` y `agent.faction.name`

### `collection.html` — Colección Personal
- **Propósito**: Gestión de inventario del usuario
- **Elementos clave**:
  - Mensajes flash (`{% if messages %}`)
  - Checkboxes pre-marcados si el agente está en `user_chars`
  - Botón "Guardar Colección"
  - Enlaces a recomendaciones, catálogo y logout

### `report.html` — Reporte de Simulación
- **Propósito**: Muestra el resultado del simulador manual
- **Elementos clave**:
  - Puntaje total del equipo
  - Estado del balance de roles (✅/❌)
  - Por cada agente: nombre, rango, facción, atributo, especialidad, sinergia (✅/❌)
  - Enlaces a nuevo simulador y catálogo

### `recommendations.html` — Recomendaciones Automáticas
- **Propósito**: Top 5 equipos generados automáticamente
- **Elementos clave**:
  - Lista ordenada numerada (`<ol>`)
  - Por cada equipo: puntaje, balance de rol, miembros con detalles de sinergia
  - Mensaje si hay < 3 agentes

### `register.html` — Registro
- **Propósito**: Formulario de registro
- **Elementos clave**: `{{ form.as_p }}`, enlace a login

### `login.html` — Inicio de Sesión
- **Propósito**: Formulario de login (usa `auth_views.LoginView`)
- **Elementos clave**: `{{ form.as_p }}`, enlace a registro

---

## 9. Fixtures (Datos Semilla)

El archivo `zzz_fixtures.json` contiene datos precargados para poblar la base de datos.

### Atributos (5):
| ID | Nombre |
|---|---|
| 1 | Fire |
| 2 | Electric |
| 3 | Ice |
| 4 | Physical |
| 5 | Ether |

### Especialidades (5):
| ID | Nombre |
|---|---|
| 1 | Attack |
| 2 | Stun |
| 3 | Anomaly |
| 4 | Support |
| 5 | Defense |

### Facciones (3):
| ID | Nombre |
|---|---|
| 1 | Cunning Hares |
| 2 | Belobog Heavy Industries |
| 3 | Victoria Housekeeping |

### Agentes (6):
| ID | Nombre | Rango | Facción | Atributo | Especialidad |
|---|---|---|---|---|---|
| 1 | Anby Demara | A | Cunning Hares | Electric | Stun |
| 2 | Nicole Demara | A | Cunning Hares | Ether | Support |
| 3 | Billy Kid | A | Cunning Hares | Physical | Attack |
| 4 | Ellen Joe | S | Victoria Housekeeping | Ice | Attack |
| 5 | Von Lycaon | S | Victoria Housekeeping | Ice | Stun |
| 6 | Koleda Belobog | S | Belobog Heavy Industries | Fire | Stun |

### Comando para cargar:
```bash
python manage.py loaddata teambuilder/fixtures/zzz_fixtures.json
```

---

## 10. Flujo de Datos Completo

### A. Usuario Invitado → Simulador Manual

```
1. GET  /simulador/
   → guest_simulator()
   → SELECT * FROM agent + select_related
   → Render: builder.html (checkboxes)

2. POST /simulador/  (3 agentes seleccionados)
   → guest_simulator()
   → Validar: len(selected_ids) == 3
   → SELECT * FROM agent WHERE id IN (ids)
   → get_best_teams(agents, top_n=1)
   → Render: report.html (resultado)
```

### B. Usuario Registrado → Gestión de Colección

```
1. GET  /coleccion/
   → user_collection() [@login_required]
   → SELECT * FROM agent
   → SELECT agent_id FROM user_character WHERE user=X AND owned=True
   → Render: collection.html (checkboxes pre-marcados)

2. POST /coleccion/
   → user_collection() [@login_required]
   → UPDATE user_character SET owned=False WHERE user=X
   → FOR cada ID en owned_agents:
       INSERT OR UPDATE user_character SET owned=True
   → Redirect: /coleccion/ (con mensaje success)
```

### C. Usuario Registrado → Recomendador Automático

```
1. GET  /recomendar/
   → automated_recommendation() [@login_required]
   → SELECT agent_id FROM user_character WHERE user=X AND owned=True
   → SELECT * FROM agent WHERE id IN (owned_ids) + select_related
   → IF count < 3: mensaje warning
   → ELSE: get_best_teams(agents, top_n=5)
       → itertools.combinations(agents, 3)
       → Evaluar sinergias + balance de roles
       → Ordenar por puntaje descendente
       → Top 5
   → Render: recommendations.html
```

---

## 11. Configuración del Entorno

### Requisitos (`requirements.txt`):
```
asgiref==3.11.1
Django==5.2.15
sqlparse==0.5.5
tzdata==2026.2
```

### Settings Clave (`settings.py`):
- **Base de datos**: SQLite3 (`db.sqlite3`) en desarrollo
- **Debug**: `True` (desarrollo)
- **Template DIRS**: `BASE_DIR / 'templates'`
- **Static files**: `BASE_DIR / 'static'`
- **Login URL**: `/login/`
- **Login Redirect**: `agent_catalog` (raíz `/`)
- **Auth**: Sistema nativo de Django (`django.contrib.auth`)

### Comandos Útiles:

```bash
# Migraciones
python manage.py makemigrations
python manage.py migrate

# Cargar datos semilla
python manage.py loaddata teambuilder/fixtures/zzz_fixtures.json

# Crear superusuario
python manage.py createsuperuser

# Ejecutar servidor de desarrollo
python manage.py runserver

# Consola interactiva Django
python manage.py shell
```

---

## 12. 📊 Progreso del Proyecto — Checklist de Implementación

### Leyenda:
| Símbolo | Significado |
|---|---|
| ✅ | Completado |
| 🔶 | Parcial / Mejorable |
| ❌ | No iniciado / Pendiente |

---

### 🏗️ FASE 1: FUNDACIÓN — Modelos y Base de Datos *(100% — COMPLETADA)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ Modelo `Faction` | ✅ Completo | Campos: `name`, `description`. Creado y migrado. |
| ✅ Modelo `Attribute` | ✅ Completo | Campos: `name`. Creado y migrado. |
| ✅ Modelo `Specialty` | ✅ Completo | Campos: `name`. Creado y migrado. |
| ✅ Modelo `Agent` | ✅ Completo | Campos: `name`, `rank`, 3 FKs (faction, attribute, specialty), `image_url`. Creado y migrado. |
| ✅ Modelo `UserCharacter` | ✅ Completo | Tabla intermedia User↔Agent con `owned`. `unique_together`. Creado y migrado. |
| ✅ Modelo `Team` | ✅ Completo | Campos: `user`, `name`, `agents` (M2M), `created_at`. Creado y migrado. |
| ✅ Migración inicial | ✅ Aplicada | `0001_initial.py` — Crea todas las tablas en SQLite3. |
| ✅ Fixtures (datos semilla) | ✅ Cargables | 6 agentes, 5 atributos, 5 especialidades, 3 facciones en `zzz_fixtures.json`. |

---

### 🧠 FASE 2: LÓGICA DE NEGOCIO — Motor de Sinergias *(100% — COMPLETADA)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ Algoritmo `get_best_teams()` | ✅ Completo | Evaluación de combinaciones con `itertools.combinations`. |
| ✅ Puntuación por sinergia pasiva | ✅ Implementado | +10 pts por agente que comparte facción O atributo con al menos 1 aliado (max 30 pts). |
| ✅ Puntuación por balance de roles | ✅ Implementado | +5 pts si hay al menos 1 "Attack" + 1 "Stun" en el trío. |
| ✅ Ranking descendente | ✅ Implementado | Los equipos se ordenan por `total_score` de mayor a menor. |
| ✅ Top N configurable | ✅ Implementado | Parámetro `top_n` en la función (1 para simulador, 5 para recomendador). |

---

### 🌐 FASE 3: VISTAS Y URLs *(95% — CASI COMPLETA)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ Ruta `/` → `agent_catalog` | ✅ Completo | GET. Muestra todos los agentes. |
| ✅ Ruta `/simulador/` → `guest_simulator` | ✅ Completo | GET (formulario) + POST (evaluación). Sin restricción de acceso. |
| ✅ Ruta `/coleccion/` → `user_collection` | ✅ Completo | GET (checkboxes) + POST (guardar). Protegido con `@login_required`. |
| ✅ Ruta `/recomendar/` → `automated_recommendation` | ✅ Completo | GET. Genera Top 5 equipos. Protegido con `@login_required`. |
| ✅ Ruta `/registro/` → `register` | ✅ Completo | GET (form) + POST (crear usuario + auto-login). |
| ✅ Ruta `/login/` → `auth_views.LoginView` | ✅ Completo | Login estándar de Django con template personalizado. |
| ✅ Ruta `/logout/` → `custom_logout` | ✅ Completo | Logout con mensaje informativo. |
| 🔶 **Filtros en recomendaciones** (elemento + modo) | ❌ **Pendiente** | El recomendador no tiene filtros opcionales aún. Solo usa toda la colección. |
| ❌ **Guardar equipos desde recomendaciones** | ❌ **Pendiente** | El modelo `Team` existe pero no hay vista ni template para guardar. |

---

### 🎨 FASE 4: PLANTILLAS (Templates) *(70% — EN PROGRESO)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ `builder.html` — Simulador manual | ✅ Completo | Formulario con checkboxes y botón "Generar Equipo". |
| ✅ `catalog.html` — Catálogo público | ✅ Completo | Lista de agentes con nombre y facción. |
| ✅ `collection.html` — Colección personal | ✅ Completo | Checkboxes pre-marcados, mensajes flash, enlaces. |
| ✅ `login.html` — Inicio de sesión | ✅ Completo | Formulario estándar con `{{ form.as_p }}`. |
| ✅ `register.html` — Registro | ✅ Completo | Formulario estándar con `{{ form.as_p }}`. |
| ✅ `recommendations.html` — Top 5 equipos | ✅ Completo | Lista ordenada con puntajes, roles y sinergias. |
| ✅ `report.html` — Reporte de simulación | ✅ Completo | Resultado detallado del equipo evaluado. |
| 🔶 **Bootstrap 5 vía CDN** | ❌ **Pendiente** | Todas las plantillas usan HTML plano sin framework CSS. |
| 🔶 **Diseño responsive** | ❌ **Pendiente** | Sin estilos, se ve básico en móvil/escritorio. |
| 🔶 **Barra de navegación** | ❌ **Pendiente** | No hay navbar; los enlaces están sueltos en cada template. |

---

### 🔧 FASE 5: ADMINISTRACIÓN Y CONFIGURACIÓN *(40% — INICIADA)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ `settings.py` configurado | ✅ Completo | SQLite3, apps, templates, static, auth. |
| ✅ `requirements.txt` | ✅ Completo | Django 5.2.15 + dependencias. |
| ✅ `.gitignore` | ✅ Creado | Ignorar `db.sqlite3`, `__pycache__`, entornos virtuales. |
| 🔶 **Panel Admin** | ❌ **Pendiente** | `admin.py` está vacío — no se pueden gestionar agentes desde el admin. |
| 🔶 **Estáticos (CSS/JS)** | ❌ **Pendiente** | Directorio `static/` existe pero está vacío. |
| 🔶 **Documentación** | ✅ **Completa** | Este archivo `DOCUMENTACION_PROYECTO.md`. |

---

### 🧪 FASE 6: CALIDAD Y TESTING *(0% — NO INICIADA)*

| Item | Estado | Descripción |
|---|---|---|
| ❌ Tests unitarios del motor | ❌ **Pendiente** | `tests.py` existe pero está vacío. Sin tests para `get_best_teams()`. |
| ❌ Tests de vistas | ❌ **Pendiente** | No hay tests de integración para las vistas (GET/POST). |
| ❌ Tests de autenticación | ❌ **Pendiente** | No hay tests para registro, login y logout. |

---

### 🚀 FASE 7: MVP COMPLETO — Resumen Global

| Área | Progreso | Estado |
|---|---|---|
| 🗄️ **Modelos y DB** | ██████████ 100% | ✅ **Completado** |
| 🧠 **Motor de Sinergias** | ██████████ 100% | ✅ **Completado** |
| 🌐 **Vistas y URLs** | ████████░░ 80% | 🔶 Casi listo (faltan filtros + guardar) |
| 🎨 **Plantillas HTML** | ██████░░░░ 60% | 🔶 Funcional pero sin estilo visual |
| 🔧 **Admin y Config** | ████░░░░░░ 40% | 🔶 Admin vacío, static vacío |
| 🧪 **Testing** | ░░░░░░░░░░ 0% | ❌ No iniciado |
| 📋 **Documentación** | ██████████ 100% | ✅ **Completado** |
| | **Total General** | **🔶 ~63% completado** |

---

### 📋 Checklist MVP vs Documento Original de Contexto

Basado en el documento original v2.1, estos son los requerimientos clasificados por prioridad:

#### 🟢 Núcleo Obligatorio (1 mes) — Para considerar el MVP completo

| # | Requerimiento | Estado |
|---|---|---|
| 1 | Modelo de datos simplificado y migrado | ✅ **Completado** — 6 modelos migrados |
| 2 | Carga manual de agentes vía admin | ❌ **Pendiente** — `admin.py` vacío, fixtures sí existen |
| 3 | Auth (registro + login) | ✅ **Completado** — Registro, login y logout funcionales |
| 4 | Gestión de colección personal | ✅ **Completado** — Vista `user_collection` funcional |
| 5 | Motor de sinergias (regla simple) | ✅ **Completado** — `get_best_teams()` implementado |
| 6 | Generador con filtros | 🔶 **Parcial** — Genera equipos pero **sin filtros** de elemento/modo |
| 7 | Guardado y listado de equipos | ❌ **Pendiente** — Modelo `Team` existe, vista no implementada |

#### 🟡 Secundario (si hay tiempo)

| # | Requerimiento | Estado |
|---|---|---|
| 8 | Validador manual para invitados | ✅ **Completado** — `guest_simulator` público |
| 9 | Refinamiento visual con Bootstrap | ❌ **Pendiente** — HTML plano sin Bootstrap |
| 10 | Pruebas unitarias del motor | ❌ **Pendiente** — `tests.py` vacío |
| 11 | Condiciones de activación compuestas | ❌ **Pendiente** — Solo condición simple (facción O atributo) |

#### 🔴 Fuera de scope (no planificado)

| # | Requerimiento | Nota |
|---|---|---|
| — | Sistema de búsqueda de equipos | No planificado |
| — | Recuperación de contraseña | No planificado |
| — | Scraper automático de agentes | No planificado |
| — | Tablas de etiquetas independientes | No planificado (se usan choices en modelos) |

---

### 🎯 PRÓXIMOS PASOS RECOMENDADOS (Priorizados)

```
┌─────────────────────────────────────────────────────────────┐
│ 🥇 PRIORIDAD 1 — MVP Básico (lo que falta)                  │
├─────────────────────────────────────────────────────────────┤
│ 1. Registrar modelos en admin.py para CRUD desde el panel   │
│ 2. Implementar filtros (elemento + modo) en recomendaciones │
│ 3. Implementar vista para guardar equipos en Team           │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 🥈 PRIORIDAD 2 — UI/UX                                      │
├─────────────────────────────────────────────────────────────┤
│ 4. Agregar Bootstrap 5 vía CDN a todas las plantillas       │
│ 5. Crear barra de navegación (navbar) con enlaces           │
│ 6. Hacer diseño responsive                                  │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 🥉 PRIORIDAD 3 — Calidad                                    │
├─────────────────────────────────────────────────────────────┤
│ 7. Escribir tests unitarios para get_best_teams()           │
│ 8. Escribir tests de integración para vistas                │
│ 9. Preparar para PostgreSQL y deploy                        │
└─────────────────────────────────────────────────────────────┘
```

---

*Documento generado en base al análisis completo del código fuente del proyecto.*  
*Última actualización: Junio 2026 — Progreso general estimado: ~63%*
