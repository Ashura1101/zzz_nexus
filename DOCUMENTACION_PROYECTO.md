# 📘 Documentación Completa del Proyecto: **ZZZ Smart Squad Builder & Synergy Recommender**

## Índice
1. [Visión General](#1-visión-general)
2. [Stack Tecnológico](#2-stack-tecnológico)
3. [Estructura del Proyecto (Árbol ASCII)](#3-estructura-del-proyecto-árbol-ascii)
4. [Modelo de Datos](#4-modelo-de-datos)
5. [Sistema de Rutas (URLs)](#5-sistema-de-rutas-urls)
6. [Guía de Usuario](#6-guía-de-usuario--cómo-usar-zzz-nexus)
7. [Vistas (Views)](#7-vistas-views)
8. [Motor de Sinergias (Utils)](#8-motor-de-sinergias-utilspy)
9. [Sistema de Internacionalización (i18n)](#9--sistema-de-internacionalización-i18n)
10. [Templates (Plantillas)](#10-templates-plantillas)
11. [Fixtures (Datos Semilla)](#11-fixtures-datos-semilla)
12. [Flujo de Datos Completo](#12-flujo-de-datos-completo)
13. [Configuración del Entorno](#13-configuración-del-entorno)
14. [Progreso del Proyecto](#14--progreso-del-proyecto--checklist-de-implementación)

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
├── DOCUMENTACION_PROYECTO.md                 # 📄 Documentación principal
├── DOCUMENTACION_BD_MIGRACIONES_DATOS.md     # 📄 Documentación técnica de BD
│
├── backup.py                                 # 💾 Script de respaldo automático
│
├── static/                                   # 🎨 Archivos estáticos (CSS, JS)
│   └── teambuilder/
│       ├── css/                              #   🎨 6 hojas de estilo externalizadas
│       │   ├── main.css                      #     Estilos globales (554 líneas)
│       │   ├── builder.css                   #     Estilos del simulador
│       │   ├── catalog.css                   #     Estilos del catálogo
│       │   ├── collection.css                #     Estilos de colección
│       │   ├── recommendations.css           #     Estilos de recomendaciones
│       │   └── report.css                    #     Estilos del reporte
│       │
│       └── js/                               #   ⚙️ 7 scripts JavaScript
│           ├── main.js                       #     Funciones principales
│           ├── builder.js                    #     Lógica del simulador
│           ├── catalog.js                    #     Lógica del catálogo
│           ├── toggle-images.js              #     Mostrar/ocultar imágenes
│           ├── i18n.js                       #     🌍 Diccionarios ES/EN (~230 claves)
│           ├── i18n-init.js                  #     🌍 Motor de aplicación automática
│           └── i18n-game.js                  #     🌍 Traducciones oficiales del juego
│
├── media/                                    # 🖼️ Archivos multimedia subidos
│   ├── favicon.png                           #   Icono del sitio
│   ├── agents/                               #   📸 Imágenes de agentes (JPG)
│   └── icons/                                #   🎯 Iconos (Atributos de los agentes)
│
├── backups/                                  # 💾 Respaldos automáticos del proyecto
│   ├── backup_20260626_025442.zip
│   ├── backup_20260626_134252.zip
│   ├── backup_20260626_154652.zip
│   ├── backup_20260626_222540.zip
│   ├── backup_20260627_003228.zip
│   ├── backup_20260627_004810.zip
│   ├── backup_20260627_013227.zip
│   ├── backup_20260627_222842.zip
│   ├── backup_20260629_030737.zip
│   └── test-inicial.zip
│
├── scripts/                                  # 🔧 Scripts de automatización y datos
│   ├── fetch_all_prydwen.py                  #   Scraper inicial de Prydwen.gg
│   ├── fetch_more_prydwen.py                 #   Scraper extendido
│   ├── fetch_remaining_prydwen.py            #   Scraper de agentes restantes
│   ├── verify_wiki_data.py                   #   Verificación con Fandom Wiki API
│   ├── info_extractor_ad_ability.py          #   Extractor de Additional Abilities
│   ├── translate_descriptions.py             #   Traducción EN→ES de habilidades
│   ├── compare_data.py                       #   Comparación de datos scrapeados
│   ├── analyze_mismatches.py                 #   Análisis de discrepancias
│   ├── additional_abilities.json             #   📄 Fixture JSON (53 agentes)
│   ├── additional_abilities.txt              #   📄 Versión texto legible
│   └── debug_logs/                           #   📁 Logs de depuración
│       ├── scraper_execution.log
│       ├── dump_anby-demara.html
│       ├── dump_nicole-demara.html
│       ├── dump_billy-kid.html
│       ├── error_anby-demara.png
│       ├── error_nicole-demara.png
│       └── error_billy-kid.png
│
├── zzz_nexus/                                # 📁 Configuración principal del proyecto
│   ├── __init__.py                           #   📄 Marca el directorio como paquete Python
│   ├── settings.py                           #   ⚙️ Configuración global
│   │   # - INSTALLED_APPS, DATABASES, TEMPLATES
│   │   # - STATICFILES_DIRS, MEDIA_URL, MEDIA_ROOT
│   │   # - LOGIN_URL / LOGIN_REDIRECT_URL
│   │
│   ├── urls.py                              #   🧭 Router principal de URLs
│   │   # - admin/          → Django Admin
│   │   # - '' (raíz)      → teambuilder.urls
│   │
│   ├── wsgi.py                              #   🌐 Entrypoint WSGI para producción
│   ├── asgi.py                              #   🌐 Entrypoint ASGI (WebSockets)
│   └── __init__.py
│
└── teambuilder/                              # 📁 Aplicación Django (núcleo del proyecto)
    ├── __init__.py
    │
    ├── apps.py                              #   📄 Configuración de la app
    │
    ├── models.py                            #   🗄️ 6 modelos de datos
    │   # - Faction, Attribute, Specialty (catálogos)
    │   # - Agent (principal, con ImageField + JSONField)
    │   # - UserCharacter (colección del usuario)
    │   # - Team (equipos guardados)
    │
    ├── views.py                             #   👁️ 6 vistas + auth
    │   # - agent_catalog()       → Catálogo + gestión inventario (POST)
    │   # - guest_simulator()     → Simulador manual
    │   # - user_collection()     → Vitrina personal + equipos guardados
    │   # - automated_recommendation() → Recomendador con filtros
    │   # - save_team()           → Guardar equipo en DB
    │   # - register() / custom_logout()
    │
    ├── urls.py                              #   🧭 8 rutas
    │   # /, /simulador/, /coleccion/, /recomendar/
    │   # /equipos/guardar/, /registro/, /login/, /logout/
    │
    ├── utils.py                             #   🧠 Motor de sinergias avanzado
    │   # - get_best_teams()      → Sistema POINTS (max 77 pts)
    │   # - evaluate_team()       → Wrapper para simulador
    │   # - find_and_diagnose_agents()
    │   # - test_team_combination()
    │   # - generate_debug_report()
    │
    ├── admin.py                             #   🔧 6 modelos registrados con filtros
    ├── tests.py                             #   🧪 Tests unitarios (pendiente)
    │
    ├── migrations/                          #   📁 3 migraciones aplicadas
    │   ├── __init__.py
    │   ├── 0001_initial.py                  #   🏗️ 6 tablas iniciales
    │   ├── 0002_alter_agent_image_url.py    #   🔧 Modificación de image_url
    │   └── 0003_remove_agent_image_url_agent_image.py  # 🔧 Reemplazo por ImageField
    │
    ├── fixtures/                            #   📁 Datos semilla
    │   ├── zzz_fixtures.json                #   🌱 9 facciones, 6 atributos, 6 especialidades
    │   └── agents_seed.json                 #   🌱 33 agentes (v1.0 a v2.0)
    │
    └── templates/                           #   📁 8 plantillas HTML
        └── teambuilder/
            ├── base.html                    #     🎨 Template base (CSS ciberpunk)
            ├── catalog.html                 #     📋 Catálogo con gestión de inventario
            ├── builder.html                 #     🛠️ Simulador manual
            ├── collection.html              #     📦 Vitrina personal + equipos guardados
            ├── report.html                  #     📊 Reporte de simulación
            ├── recommendations.html         #     🏆 Top 5 + filtros + guardar equipo
            ├── register.html                #     ✍️ Registro (diseño independiente)
            └── login.html                   #     🔑 Login (diseño independiente)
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

## 6. Guía de Usuario — Cómo Usar ZZZ Nexus

### 6.1 Para Usuarios Invitados (Sin Registro)

Como invitado puedes usar el **Simulador Manual** y navegar el **Catálogo**. No necesitas crear cuenta.

### 6.2 Para Usuarios Registrados

Regístrate para desbloquear: gestión de colección, recomendaciones automáticas y guardado de equipos.

---

### 🚶 Flujo de Navegación Recomendado

```
                    ┌──────────────────────┐
                    │   🏠 PÁGINA INICIAL   │
                    │   / (Catálogo Global) │
                    └──────────┬───────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                 ▼
   ┌──────────────────┐ ┌──────────────┐ ┌──────────────────┐
   │  🔍 EXPLORAR      │ │ ✏️ GESTIONAR  │ │ 🛠️ SIMULADOR     │
   │  Catálogo Global  │ │  Mi Colección│ │  Manual (3 agents)│
   │  Ver todos los    │ │  Marcar      │ │  Seleccionar y    │
   │  agentes con sus  │ │  agentes que │ │  evaluar sinergia │
   │  stats            │ │  posees      │ │  al instante      │
   └────────┬─────────┘ └──────┬───────┘ └────────┬─────────┘
            │                  │                   │
            │    (tras marcar  │                   │
            │     tus agents)  │                   │
            │                  ▼                   │
            │       ┌──────────────────────┐       │
            └──────→│ 🤖 RECOMENDADOR      │←──────┘
                    │  Automático          │
                    │  Filtros: Atributo,  │
                    │  Especialidad, Rango │
                    │  Top 5 mejores       │
                    │  equipos + puntaje   │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  💾 GUARDAR EQUIPO    │
                    │  (si estás logeado)   │
                    │  Se guarda en tu      │
                    │  vitrina personal     │
                    └──────────┬───────────┘
                               │
                    ┌──────────▼───────────┐
                    │  👤 MI COLECCIÓN      │
                    │  Ver agentes owned +  │
                    │  equipos guardados    │
                    └──────────────────────┘
```

### 🧭 Paso a Paso: Primeros Pasos

#### 🔹 Paso 1: Explora el Catálogo
1. Al entrar, ves el **Catálogo Global** con todos los agentes del juego.
2. Cada tarjeta muestra: nombre, rango (S/A), facción, atributo y especialidad.
3. Usa los filtros de búsqueda si están disponibles.
4. Si estás logeado, verás un checkmark en los agentes que ya posees.

#### 🔹 Paso 2: Gestiona tu Colección
1. Haz clic en **"Gestionar mi Inventario"** (si estás logeado).
2. Marca/desmarca los agentes que tienes en tu cuenta de ZZZ.
3. Presiona **"Guardar Cambios"** — se aplica el algoritmo Delta (solo cambios, no recarga todo).
4. También puedes marcar agentes directamente desde el Catálogo sin abrir la vista de gestión.

#### 🔹 Paso 3: Simula Equipos (Invitados)
1. Ve al **Simulador Manual**.
2. Selecciona exactamente **3 agentes** (el botón se desbloquea al llegar a 3).
3. Presiona **"Generar Equipo"**.
4. El reporte muestra: puntaje total, balance de roles, sinergias activas por agente y desglose.

#### 🔹 Paso 4: Genera Recomendaciones (Registrados)
1. Ve a **"Recomendaciones"**.
2. Opcional: usa los **filtros** (Atributo, Especialidad, Rango) para refinar resultados.
3. El sistema analiza **todas las combinaciones posibles** de tus agentes.
4. Recibes el **Top 5** con puntajes, sinergias y desglose.

#### 🔹 Paso 5: Guarda tus Equipos
1. En la vista de recomendaciones, cada equipo tiene un botón **"Guardar Equipo"**.
2. Ponle un nombre (opcional) o se genera automáticamente.
3. El equipo aparece en tu **"Mi Colección"** bajo "Escuadrones Tácticos Guardados".

#### 🔹 Paso 6: Administra (Admin)
1. Ve a `/admin/` y logeate como superusuario.
2. Gestiona agentes, facciones, atributos, especialidades.
3. Sube imágenes de agentes (se convierten automáticamente a JPG).
4. Define `additional_ability_requirements` para cada agente (condiciones compuestas).

### 🎯 Tips para Maximizar el Uso

| Tip | Descripción |
|---|---|
| **Mantén tu colección actualizada** | Las recomendaciones solo usan agentes que marques como "owned" |
| **Usa filtros** | Si buscas un equipo específico (ej: solo Electric), filtra por atributo |
| **Guarda tus mejores equipos** | Así los tienes siempre disponibles en tu vitrina |
| **Explora combinaciones** | Usa el simulador manual para probar tríos específicos |
| **La puntuación máxima es 77** | 3 pasivas (45) + Stun (10) + DPS (7) + Disorder (10) + Mono (5) = 77 |
| **Equipos de 3 Anomalías** | No reciben penalización por mismo rol (sí es viable en ZZZ) |
| **Idioma** | Puedes alternar entre Español/Inglés con el selector de idioma |


## 7. Vistas (Views)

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

## 8. Motor de Sinergias (`utils.py`)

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

## 9. 🌍 Sistema de Internacionalización (i18n)

### 9.1 Arquitectura General

El sistema i18n de ZZZ Nexus está diseñado para ser **ultra-escalable**: cualquier texto nuevo que se agregue al proyecto se traduce automáticamente sin necesidad de modificar el código JS. Está compuesto por **3 archivos JavaScript** que se cargan en orden:

```
base.html
  └── <script src="i18n.js">          (1) Diccionarios + API base
  └── <script src="i18n-game.js">     (2) Traducciones oficiales del juego
  └── <script src="i18n-init.js">     (3) Motor de aplicación automática
```

### 9.2 Archivo 1: `i18n.js` — Diccionarios y API Base

**Propósito:** Define el objeto global `window.i18n` con los diccionarios de traducción y la API pública.

#### Estructura del Diccionario

```javascript
window.i18n.translations = {
  es: {
    "Catálogo de Agentes": "Catálogo de Agentes",
    "Login": "Iniciar sesión",
    "Generar Equipo": "Generar Equipo",
    // ... ~230 claves en español
  },
  en: {
    "Catálogo de Agentes": "Agent Catalog",
    "Login": "Login",
    "Generar Equipo": "Generate Team",
    // ... ~230 claves en inglés
  }
};
```

**Regla de funcionamiento:** La clave es el texto en español, el valor es la traducción. Si no hay traducción para un idioma, se devuelve la clave original (fallback seguro).

#### API Pública

| Método | Descripción |
|---|---|
| `window.i18n.setLang('en')` | Cambia el idioma actual y re-aplica todas las traducciones |
| `window.i18n.t('clave')` | Traduce una clave específica. Si no existe, devuelve la clave |
| `window.i18n.apply()` | Aplica todas las traducciones al DOM (implementado en i18n-init.js) |
| `window.i18n.current` | Idioma actual (`'es'` por defecto) |

### 9.3 Archivo 2: `i18n-game.js` — Traducciones Oficiales del Juego

**Propósito:** Contiene las traducciones oficiales de términos de *Zenless Zone Zero*: atributos, especialidades, facciones y habilidades adicionales.

#### Diccionarios Especializados por Categoría

```javascript
// Atributos (traducción oficial del juego)
window.i18n.translations.es.Attributes = {
  'Electric': 'Eléctrico',
  'Ether': 'Éter',
  'Fire': 'Ígneo',
  'Ice': 'Glacial',
  'Physical': 'Físico',
  'Auric Ink': 'Tinta Áurea'
};

// Especialidades (roles oficiales)
window.i18n.translations.es.Specialties = {
  'Anomaly': 'Anómalo',
  'Attack': 'Atacante',
  'Stun': 'Aturdidor',
  'Support': 'Auxiliar',
  'Defense': 'Defensivo',
  'Rupture': 'Disruptivo'
};

// Facciones (nombres oficiales en español)
window.i18n.translations.es.Facciones = {
  'Cunning Hares': 'Liebres Astutas',
  'Belobog Heavy Industries': 'Construcciones Belobog',
  'Victoria Housekeeping Co.': 'Servicios Victoria',
  'Sons of Calydon': 'Hijos de Calidón',
  'Obol Squad': 'Batallón Óbolos',
  'Stars of Lyra': 'Estrellas de Lyra',
  'Yunkui Summit': 'Pináculo Yunkui'
};
```

#### Traducción de Habilidades Adicionales (Additional Abilities)

El archivo contiene **~30 habilidades traducidas EN→ES** con textos largos y complejos. Ejemplo:

```javascript
window.i18n.translations.es.AdditionalAbilities = {
  "When another character in your squad shares the same Attribute or Faction: When Anby's Dodge Counter hits an enemy, she gains an extra 7.2 Energy.":
  "Cuando otro personaje de tu escuadrón comparte el mismo atributo o facción: Al golpear a un enemigo con el contraataque de evasión de Anby, ella obtiene 7,2 de energía adicional."
};
```

#### Inyección de Compatibilidad

Al final del archivo, se hace un **merge automático** de todos los sub-diccionarios al diccionario raíz:

```javascript
['es', 'en'].forEach(function (lang) {
  var base = window.i18n.translations[lang];
  Object.assign(base, base.Attributes, base.Specialties, base.Facciones, base.AdditionalAbilities);
});
```

Esto permite que cualquier texto (ya sea "Electric", "Anomaly" o la descripción completa de una habilidad) se pueda traducir con `t('Electric')` sin importar en qué sub-diccionario esté.

### 9.4 Archivo 3: `i18n-init.js` — Motor de Aplicación Automática

**Propósito:** Es el cerebro del sistema. Escanea el DOM, traduce textos estáticos y dinámicos, y observa cambios futuros.

#### 9.4.1 Traducción Estática con `data-i18n`

En los templates HTML, se usa el atributo `data-i18n` para marcar textos traducibles:

```html
<!-- Antes: texto fijo -->
<h1>Catálogo de Agentes</h1>

<!-- Después: texto traducible -->
<h1 data-i18n="Catálogo de Agentes">Catálogo de Agentes</h1>
```

El motor busca todos los elementos con `data-i18n` y reemplaza su contenido:

```javascript
function applyStaticTranslations(targetNode) {
  var elements = root.querySelectorAll('[data-i18n]');
  elements.forEach(function (el) {
    var key = el.getAttribute('data-i18n');
    var translation = t(key);
    if (translation && translation !== key) {
      el.textContent = translation;
    }
  });
}
```

También soporta `data-i18n-placeholder` para inputs:

```html
<input data-i18n-placeholder="Buscar agente..." placeholder="Buscar agente...">
```

#### 9.4.2 Traducción Dinámica Recursiva (El Secreto de la Escalabilidad)

La función `autoTranslateValue()` analiza **cualquier objeto JavaScript** de manera profunda y traduce automáticamente **todos los strings** que encuentre:

```javascript
function autoTranslateValue(value) {
  if (typeof value === 'string') return t(value);           // Traduce strings
  if (Array.isArray(value)) return value.map(autoTranslateValue); // Arrays
  if (typeof value === 'object') {                          // Objetos anidados
    var copy = Object.assign({}, value);
    for (var prop in copy) copy[prop] = autoTranslateValue(copy[prop]);
    return copy;
  }
  return value; // Números, booleanos, null sin alterar
}
```

Esto significa que **cualquier dato nuevo** que se agregue al sistema (nuevos agentes, nuevas habilidades, nuevas estadísticas) se traducirá automáticamente sin necesidad de escribir código adicional.

#### 9.4.3 Modo Inmersivo Inteligente

El `applyImmersiveMode()` escanea **todo el texto del DOM** (incluso sin `data-i18n`) y reemplaza cualquier texto que coincida con una clave de traducción:

```javascript
function processNode(node) {
  if (node.nodeType === Node.TEXT_NODE) {
    var txt = node.nodeValue;
    for (var i = 0; i < keys.length; i++) {
      if (txt.indexOf(k) !== -1) {
        txt = txt.replace(new RegExp(escapeRegex(k), 'g'), dict[k]);
      }
    }
    node.nodeValue = txt;
  }
}
```

Esto captura textos que vienen del backend (Django) o que fueron generados dinámicamente sin `data-i18n`.

#### 9.4.4 Observador Automático (MutationObserver)

El sistema usa un `MutationObserver` para detectar **cambios futuros en el DOM** y traducir automáticamente cualquier contenido nuevo que se agregue:

```javascript
var observer = new MutationObserver(function (mutations) {
  mutations.forEach(function (mutation) {
    if (mutation.addedNodes.length > 0) {
      mutation.addedNodes.forEach(function (node) {
        if (node.nodeType === Node.ELEMENT_NODE) {
          applyStaticTranslations(node);
        }
      });
    }
  });
});
observer.observe(document.body, {
  childList: true, subtree: true, attributes: true,
  attributeFilter: ['data-i18n', 'data-i18n-placeholder'],
  characterData: true
});
```

#### 9.4.5 Traducción del Título de la Pestaña

El sistema también traduce el título de la página automáticamente:

```javascript
function translatePageTitle() {
  var titleParts = document.title.split(' - ');
  var mainTitle = titleParts[0];
  var suffix = titleParts[1] ? ' - ' + titleParts[1] : '';
  var translatedMain = t(mainTitle);
  if (translatedMain && translatedMain !== mainTitle) {
    document.title = translatedMain + suffix;
  }
}
```

### 9.5 Flujo Completo de Traducción

```
1. USUARIO HACE CLIC EN "ENGLISH"
   → window.i18n.setLang('en')
   → window.i18n.current = 'en'
   → window.i18n.apply()

2. apply() EJECUTA 4 PASOS:
   ├── applyStaticTranslations()
   │   → Busca [data-i18n] en el DOM
   │   → Reemplaza texto con t('clave')
   │
   ├── translateDynamicData()
   │   → Si existe window.agentsData, lo traduce recursivamente
   │   → Si existe window.teamsData, traduce agent_ability_pairs
   │
   ├── translateJSTexts()
   │   → Traduce textos hardcodeados en JS (ej: botón toggle imágenes)
   │
   └── applyImmersiveMode()
       → Escanea todo el DOM en busca de textos traducibles
       → Reemplaza coincidencias aunque no tengan data-i18n

3. MUTATIONOBSERVER (siempre activo)
   → Detecta nuevos nodos agregados al DOM
   → Aplica traducciones automáticamente
```

### 9.6 Cómo Agregar Nuevas Traducciones

#### Paso 1: En el Template HTML
Agrega `data-i18n="Texto en español"` al elemento:

```html
<p data-i18n="Bienvenido a ZZZ Nexus">Bienvenido a ZZZ Nexus</p>
```

#### Paso 2: En `i18n.js`
Agrega la entrada en ambos idiomas:

```javascript
es: {
  "Bienvenido a ZZZ Nexus": "Bienvenido a ZZZ Nexus",
  // ...
},
en: {
  "Bienvenido a ZZZ Nexus": "Welcome to ZZZ Nexus",
  // ...
}
```

#### Paso 3: (Opcional) En `i18n-game.js`
Si es un término del juego (atributo, facción, especialidad, habilidad), agrégalo en el sub-diccionario correspondiente:

```javascript
window.i18n.translations.es.Attributes['NuevoAtributo'] = 'Traducción';
```

**¡Y ya está!** El sistema aplica la traducción automáticamente sin reiniciar ni recargar.

### 8.7 Ventajas del Sistema

| Característica | Beneficio |
|---|---|
| **`data-i18n` en HTML** | Fácil de implementar, no requiere JS adicional |
| **Traducción recursiva** | Cualquier objeto JS se traduce automáticamente |
| **Modo inmersivo** | Captura textos del backend sin marcado manual |
| **MutationObserver** | Traduce contenido generado dinámicamente (AJAX, JS) |
| **Sub-diccionarios** | Organización por categorías (Attributes, Facciones, etc.) |
| **Merge automático** | Todos los sub-diccionarios se fusionan al raíz |
| **Fallback seguro** | Si no hay traducción, muestra el texto original |
| **Escalabilidad** | Nuevos textos se traducen sin modificar el motor |


## 9. Templates (Plantillas)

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

## 10. Fixtures (Datos Semilla)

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
| ✅ Modelo `Faction` | ✅ Completo | `name`, `description`. 9 facciones en semilla. |
| ✅ Modelo `Attribute` | ✅ Completo | `name`. **6 atributos** (incluye **Auric Ink** v2.0). |
| ✅ Modelo `Specialty` | ✅ Completo | `name`. **6 especialidades** (incluye **Rupture** v2.0). |
| ✅ Modelo `Agent` | ✅ **MEJORADO** | `image` (ImageField + OverwriteStorage + JPG), `additional_ability_requirements` (JSONField), `ability_description`. |
| ✅ Modelo `UserCharacter` | ✅ Completo | `unique_together = (user, agent)`. |
| ✅ Modelo `Team` | ✅ Completo | M2M a Agent. **AHORA CON VISTA DE GUARDADO**. |
| ✅ Migraciones | ✅ **3 migraciones** | `0001_initial` (6 tablas), `0002_alter_agent_image_url`, `0003_remove_agent_image_url_agent_image`. |
| ✅ **Fixtures v2** | ✅ **33 agentes** | `agents_seed.json` (v1.0 a v2.0). `zzz_fixtures.json` con 9 facciones, 6 atributos, 6 especialidades. |

---

### 🧠 FASE 2: LÓGICA DE NEGOCIO — Motor de Sinergias *(100% — COMPLETADA)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ **Sistema POINTS** | ✅ Completo | 6 categorías: `additional_ability: 15`, `role_stun_present: 10`, `role_dps_present: 7`, `disorder_bonus: 10`, `mono_anomaly_bonus: 5`, `mono_attribute: 5`. Máx: 77 pts. |
| ✅ **Additional Ability avanzada** | ✅ Completo | Condiciones compuestas OR: `same_faction`, `same_attribute`, `specialty:X`. Fallback genérico. |
| ✅ **Sinergia Anomaly / Disorder** | ✅ Completo | `disorder_setup` (+10) y `mono_anomaly` (+5). |
| ✅ **Mono-Atributo** | ✅ Completo | +5 si los 3 agentes comparten atributo. |
| ✅ **Penalización 3x rol** | ✅ Completo | −12 si 3 agentes del mismo rol (excepto Anomaly). |
| ✅ **Desempate jerárquico** | ✅ Completo | 1. total_score ↓ 2. active_abilities ↓ 3. s_rank_count ↓ |
| ✅ **Validación de datos** | ✅ Completo | `_validate_agent_data()` con logging. |
| ✅ **Filtros en get_best_teams** | ✅ **NUEVO** | Parámetros `required_attribute` y `required_specialty` para filtrar combinaciones. |
| ✅ **Funciones auxiliares** | ✅ Completo | `evaluate_team()`, `find_and_diagnose_agents()`, `test_team_combination()`, `generate_debug_report()`. |
| ✅ **Logging detallado** | ✅ Completo | Logging DEBUG con formato temporal. |

---

### 🌐 FASE 3: VISTAS Y URLs *(100% — COMPLETADA)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ Ruta `/` → `agent_catalog` | ✅ **MEJORADO** | GET + POST con **algoritmo Delta** (to_add / to_remove). Muestra `user_chars` si autenticado. |
| ✅ Ruta `/simulador/` → `guest_simulator` | ✅ Completo | GET + POST. Ruta también accesible como `builder.html`. |
| ✅ Ruta `/coleccion/` → `user_collection` | ✅ **MEJORADO** | Vitrina personal + **equipos guardados** (`saved_teams` con `prefetch_related`). |
| ✅ Ruta `/recomendar/` → `automated_recommendation` | ✅ **MEJORADO** | **Filtros implementados**: atributo, especialidad y rango vía GET. Dropdowns dinámicos. |
| ✅ Ruta `/equipos/guardar/` → `save_team` | ✅ **NUEVO** | POST. Crea Team con 3 agentes + nombre opcional. Redirige al origen. |
| ✅ Ruta `/registro/` → `register` | ✅ Completo | GET + POST con auto-login. |
| ✅ Ruta `/login/` → `auth_views.LoginView` | ✅ Completo | Template personalizado. |
| ✅ Ruta `/logout/` → `custom_logout` | ✅ Completo | Mensaje informativo. |

---

### 🎨 FASE 4: PLANTILLAS (Templates) *(95% — CASI COMPLETA)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ `base.html` | ✅ **MEJORADO** | Ahora carga `main.css` desde static + `main.js` + `i18n.js` + `i18n-init.js`. |
| ✅ `catalog.html` | ✅ **MEJORADO** | CSS externalizado (`catalog.css`), JS externalizado (`catalog.js`), atributos `data-i18n` para multi-idioma. |
| ✅ `builder.html` | ✅ **MEJORADO** | CSS externalizado (`builder.css`), JS externalizado (`builder.js`), `data-i18n`. |
| ✅ `collection.html` | ✅ **MEJORADO** | CSS externalizado (`collection.css`), muestra **equipos guardados** con tarjetas. |
| ✅ `report.html` | ✅ **MEJORADO** | CSS externalizado (`report.css`), `data-i18n`. |
| ✅ `recommendations.html` | ✅ **MEJORADO** | CSS externalizado (`recommendations.css`), **barra de filtros** (atributo, especialidad, rango), **botón "Guardar Equipo"** con formulario POST a `save_team`. |
| ✅ `register.html` | ✅ Completo | Diseño ciberpunk independiente. |
| ✅ `login.html` | ✅ Completo | Diseño ciberpunk independiente. |
| ✅ **CSS externalizado** | ✅ **NUEVO** | 6 archivos CSS en `static/teambuilder/css/`: `main.css` (554 líneas), `builder.css`, `catalog.css`, `collection.css`, `recommendations.css`, `report.css`. |
| ✅ **JS externalizado** | ✅ **NUEVO** | 7 archivos JS en `static/teambuilder/js/`: `main.js`, `builder.js`, `catalog.js`, `i18n.js` (458 líneas), `i18n-init.js`, `i18n-game.js`, `toggle-images.js`. |
| ✅ **Sistema i18n multi-idioma** | ✅ **NUEVO** | `i18n.js` con diccionarios **español + inglés** (~230 traducciones cada uno). `data-i18n` en templates. `demo-i18n.html` para testing. |

---

### 🔧 FASE 5: ADMINISTRACIÓN Y CONFIGURACIÓN *(95% — CASI COMPLETA)*

| Item | Estado | Descripción |
|---|---|---|
| ✅ `settings.py` | ✅ Completo | SQLite3, apps, templates, static, auth, MEDIA_URL, MEDIA_ROOT. |
| ✅ `requirements.txt` | ✅ Completo | Django 5.2.15 + Pillow + dependencias. |
| ✅ `.gitignore` | ✅ Creado | Ignora db, __pycache__, media/, venv, backups. |
| ✅ **Panel Admin** | ✅ Completo | 6 modelos registrados con list_display, list_filter, search_fields, list_editable, filter_horizontal. |
| ✅ **Directorio `media/agents/`** | ✅ Creado | Almacena imágenes subidas de agentes. |
| ✅ **Directorio `media/icons/`** | ✅ Creado | Almacena iconos de la UI. |
| ✅ **Directorio `backups/`** | ✅ **9 backups** | Desde `backup_20260626_025442.zip` hasta `backup_20260629_030737.zip`. |
| ✅ **Scripts de datos (7 scripts)** | ✅ **NUEVO** | |
| | | `fetch_all_prydwen.py` — Scraper inicial de Prydwen.gg |
| | | `fetch_more_prydwen.py` — Scraper extendido. |
| | | `fetch_remaining_prydwen.py` — Scraper para agentes restantes. |
| | | `compare_data.py` — Compara datos scrapeados vs DB local. |
| | | `analyze_mismatches.py` — Analiza discrepancias encontradas. |
| | | `verify_wiki_data.py` — **NUEVO**: Obtiene orden cronológico desde Fandom Wiki vía API REST, scrapea Prydwen con Playwright, extrae Additional Abilities con limpieza semántica, y genera fixture JSON completo con 53 agentes. |
| | | `info_extractor_ad_ability.py` — **NUEVO**: Extractor especializado de Additional Ability. Usa 53 slugs exactos, mapping web→DB, y verdad absoluta con PKs, requisitos y rutas de imagen. Incluye limpieza de texto (clean_final_text) y generación de fixture JSON. |
| | | `translate_descriptions.py` — **NUEVO**: Script de traducción EN→ES para descripciones de habilidades. Incluye ~100 términos traducidos (facciones, atributos, especialidades, términos de juego). |
| ✅ **additional_abilities.json** | ✅ **NUEVO** | Fixture generado automáticamente con **53 agentes** (v1.0 a v2.0+). Cada entrada incluye: PK exacto, nombre, rango, facción, atributo, especialidad, ruta de imagen, `additional_ability_requirements` (condiciones reales del juego), y `ability_description` en inglés extraída de Prydwen.gg (~944 líneas). |
| ✅ **additional_abilities.txt** | ✅ **NUEVO** | Versión texto legible del mismo contenido. 53 entradas con formato: `SLUG WEB -> BASE DATOS: NOMBRE` + habilidad + descripción. |
| ✅ **debug_logs/** | ✅ **NUEVO** | Directorio con logs de depuración del scraper: HTML dumps (anby-demara, nicole-demara, billy-kid), capturas de error (error_*.png), y log de ejecución (scraper_execution.log). |
| ✅ **Documentación BD** | ✅ Completo | `DOCUMENTACION_BD_MIGRACIONES_DATOS.md`. |
| ✅ **GitHub remoto** | ✅ Conectado | `origin: https://github.com/Ashura1101/zzz_nexus` |
| 🔶 **Estáticos (CSS/JS)** | ✅ **POBLADO** | 6 CSS + 7 JS en `static/teambuilder/`. |

---

### 🧪 FASE 6: CALIDAD Y TESTING *(0% — NO INICIADA)*

| Item | Estado | Descripción |
|---|---|---|
| ❌ Tests unitarios del motor | ❌ **Pendiente** | `tests.py` vacío. Sin tests para `get_best_teams()`, `_evaluate_additional_ability()`, `_evaluate_anomaly_synergy()`. |
| ❌ Tests de vistas | ❌ **Pendiente** | Sin tests para GET/POST de las 8 rutas. |
| ❌ Tests de autenticación | ❌ **Pendiente** | Sin tests para registro, login, logout, @login_required. |

---

### 🚀 FASE 7: MVP COMPLETO — Resumen Global

| Área | Progreso | Estado | Cambio vs anterior |
|---|---|---|---|
| 🗄️ **Modelos y DB** | ██████████ 100% | ✅ **Completado** | ⬆️ +3 migraciones |
| 🧠 **Motor de Sinergias** | ██████████ 100% | ✅ **Completado** | ⬆️ +Filtros en get_best_teams |
| 🌐 **Vistas y URLs** | ██████████ 100% | ✅ **MVP COMPLETO** | ⬆️ **+15%** (save_team + filtros) |
| 🎨 **Plantillas HTML** | ██████████ 95% | ✅ **Casi completo** | ⬆️ **+5%** (CSS/JS externos, i18n, filtros, guardar) |
| 🔧 **Admin y Config** | ██████████ 90% | 🔶 Casi listo | ⬆️ **+5%** (scripts/, icons/, 9 backups) |
| 🧪 **Testing** | ░░░░░░░░░░ 0% | ❌ No iniciado | Sin cambios |
| 📋 **Documentación** | ██████████ 100% | ✅ **Completado** | Sin cambios |
| | **Total General** | **✅ ~95% completado** | ⬆️ **+10%** |

---

### 📋 Checklist MVP vs Documento Original de Contexto

#### 🟢 Núcleo Obligatorio (1 mes) — ✅ MVP COMPLETADO

| # | Requerimiento | Estado | Cambio vs anterior |
|---|---|---|---|
| 1 | Modelo de datos simplificado y migrado | ✅ **Completado** | Sin cambios |
| 2 | Carga manual de agentes vía admin | ✅ **Completado** | Sin cambios |
| 3 | Auth (registro + login) | ✅ **Completado** | Sin cambios |
| 4 | Gestión de colección personal | ✅ **Completado** — Algoritmo Delta | Sin cambios |
| 5 | Motor de sinergias (regla simple) | ✅ **SUPERADO** — Sistema POINTS avanzado | Sin cambios |
| 6 | **Generador con filtros** | ✅ **COMPLETADO** — Filtros por atributo, especialidad y rango | ⬆️ **¡NUEVO!** |
| 7 | **Guardado y listado de equipos** | ✅ **COMPLETADO** — Vista `save_team` + vitrina en colección | ⬆️ **¡NUEVO!** |

#### 🟡 Secundario (si hay tiempo)

| # | Requerimiento | Estado | Cambio |
|---|---|---|---|
| 8 | Validador manual para invitados | ✅ **Completado** | Sin cambios |
| 9 | Refinamiento visual | ✅ **SUPERADO** — CSS externo, 6 archivos, diseño ciberpunk | ⬆️ **Mejora** |
| 10 | Pruebas unitarias del motor | ❌ **Pendiente** | Sin cambios |
| 11 | Condiciones de activación compuestas | ✅ **Completado** | Sin cambios |

#### 🔴 Fuera de scope (no planificado)
Sin cambios.

---

### 🎯 PRÓXIMOS PASOS RECOMENDADOS (Sprint 4 — Calidad y Producción)

```
┌─────────────────────────────────────────────────────────────┐
│ 🥇 PRIORIDAD 1 — Testing (la gran deuda técnica)            │
├─────────────────────────────────────────────────────────────┤
│ 1. Tests unitarios para get_best_teams()                    │
│ 2. Tests para _evaluate_additional_ability()                │
│ 3. Tests para _evaluate_anomaly_synergy()                   │
│ 4. Tests de integración para vistas (GET/POST)              │
│ 5. Tests de autenticación (registro, login, logout)         │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 🥈 PRIORIDAD 2 — UX/Contenido                               │
├─────────────────────────────────────────────────────────────┤
│ 6. Agregar imágenes reales de agentes en media/agents/      │
│ 7. Finalizar traducción i18n (verificar cobertura 100%)     │
│ 8. Agregar más agentes de versiones futuras a fixtures      │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 🥉 PRIORIDAD 3 — Producción                                 │
├─────────────────────────────────────────────────────────────┤
│ 9. Migrar a PostgreSQL para producción                      │
│ 10. Configurar variables de entorno (.env)                  │
│ 11. Deploy en Railway o Render                              │
└─────────────────────────────────────────────────────────────┘
```

---

### 💡 IDEAS NUEVAS PARA MEJORAR EL PROYECTO

```
┌─────────────────────────────────────────────────────────────┐
│ 🎯 FUNCIONALIDADES CORE                                      │
├─────────────────────────────────────────────────────────────┤
│ 🔥 Sistema de "Sinergia Oculta": Bonificaciones extra       │
│    por combinaciones narrativas/lore (ej: "Hollow Raiders"  │
│    = Cunning Hares + Section 6 → +5 pts extra)              │
│                                                              │
│ 🔥 Calculadora de Daño Estimado: Algoritmo que calcule      │
│    DPS estimado del equipo basado en atributos, roles y     │
│    sinergias activas. Mostraría un número aproximado.        │
│                                                              │
│ 🔥 Comparador de Equipos: Vista que permita seleccionar     │
│    2 equipos y verlos lado a lado con sus puntajes.          │
│                                                              │
│ 🔥 Historial de Simulaciones: Guardar automáticamente las   │
│    simulaciones del guest_simulator en sesión (sin login).   │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 🎨 UI/UX                                                     │
├─────────────────────────────────────────────────────────────┤
│ 🎨 Modo Oscuro/Claro: Toggle visual con persistencia en     │
│    localStorage. Ya tenemos la paleta oscura, agregar clara. │
│                                                              │
│ 🎨 Vista "Mosaico de Sinergias": Grid visual mostrando      │
│    todas las conexiones entre agentes (facción, atributo,    │
│    especialidad) con líneas de colores.                      │
│                                                              │
│ 🎨 Tarjetas de Agente Animadas: Efecto hover 3D,            │
│    partículas, glow en bordes al seleccionar.                │
│                                                              │
│ 🎨 Loading Skeletons: Mientras se generan recomendaciones,   │
│    mostrar skeletons en lugar de "Cargando..."               │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 🧠 MOTOR DE SINERGIAS (Avanzado)                             │
├─────────────────────────────────────────────────────────────┤
│ ⚡ Puntuación por "Tiempo de Equipo": Bonus si los 3        │
│    agentes son de la misma facción (lore-accurate).          │
│                                                              │
│ ⚡ Detección de "Hypercarry": Identificar equipos donde     │
│    1 agente es el carry principal y los otros 2 son          │
│    soporte/aturdidor. Bonus especial.                        │
│                                                              │
│ ⚡ Sugerencia de Reemplazo: "Te falta un Stun. ¿Qué tal     │
│    Anby? (la tienes en tu colección)"                        │
│                                                              │
│ ⚡ Meta Analysis: Analizar qué composiciones son más         │
│    usadas en Shiyu Defense (datos estáticos o comunidad).    │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 🌐 MULTI-IDIOMA Y ACCESIBILIDAD                              │
├─────────────────────────────────────────────────────────────┤
│ 🌍 Más idiomas: Japonés, Chino, Coreano (demanda del        │
│    público de ZZZ). Los diccionarios i18n ya están listos.   │
│                                                              │
│ ♿ Accesibilidad: Modo alto contraste, texto más grande,     │
│    navegación por teclado, lectores de pantalla (aria).      │
│                                                              │
│ 🌍 Selector de idioma en la UI: Dropdown en el header       │
│    para cambiar entre ES/EN/JP/ZH/KO.                        │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 📊 DATOS Y ANALÍTICA                                         │
├─────────────────────────────────────────────────────────────┤
│ 📊 Estadísticas de Colección: "Tienes 15/33 agentes.        │
│    Te falta 55% del roster. Los más usados:..."              │
│                                                              │
│ 📊 Exportar equipo como imagen: Botón "Compartir" que       │
│    genere una imagen PNG del equipo con puntaje y agentes.   │
│                                                              │
│ 📊 Wishlist: Marcar agentes que "deseas" obtener.           │
│    "Si tuvieras a Ellen, podrías armar este equipo..."       │
│                                                              │
│ 📊 Tier List personal: Basado en tu colección, mostrar      │
│    qué agentes son más valiosos para ti.                     │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│ 🚀 PRODUCCIÓN Y DEVOPS                                       │
├─────────────────────────────────────────────────────────────┤
│ 🐳 Docker: Contenedor Docker para facilitar deploy.         │
│                                                              │
│ 🔄 CI/CD: GitHub Actions para tests automáticos en cada     │
│    push (lint + tests + build).                              │
│                                                              │
│ 📦 PWA: Progressive Web App para instalar en móvil.         │
│    Service worker + manifest.json.                           │
│                                                              │
│ 📊 Analytics: Seguimiento de uso (qué filtros usan más,     │
│    qué equipos guardan, etc.) para mejorar el algoritmo.     │
└─────────────────────────────────────────────────────────────┘
```

---

### 📈 RESUMEN DE AVANCE vs ANTERIOR (4 iteraciones)

| Aspecto | Iteración 1 | Iteración 2 | Iteración 3 | Iteración 4 (actual) | Mejora total |
|---|---|---|---|---|---|
| **Modelos** | 6 básicos | +image_url | +JSONField, +ImageField | +3 migraciones | ⭐⭐⭐ |
| **Motor** | Simple | - | POINTS completo | +Filtros en get_best_teams | ⭐⭐⭐⭐⭐ |
| **Fixtures** | 6 agentes | - | 33 agentes | +scripts de datos Prydwen | ⭐⭐⭐⭐⭐ |
| **Vistas** | CRUD básico | +select_related | +Delta, +Vitrina | **+save_team, +Filtros UI** | ⭐⭐⭐⭐ |
| **Estáticos** | ❌ Vacío | ❌ Vacío | ❌ Vacío | **✅ 6 CSS + 7 JS + i18n** | ⭐⭐⭐⭐⭐ |
| **i18n** | ❌ No | ❌ No | ❌ No | **✅ ES + EN (~230 c/u)** | ⭐⭐⭐⭐⭐ |
| **Backups** | ❌ No | ❌ No | 1 backup | **9 backups + scripts/** | ⭐⭐⭐ |
| **Progreso** | **~30%** | **~78%** | **~85%** | **✅ ~95%** | ⬆️ **+65% desde inicio** |

---

### ✅ LO NUEVO EN ESTA ITERACIÓN (Sprint 3)

| Categoría | Novedad | Impacto |
|---|---|---|
| 🌐 **Vistas** | `save_team()` — Guardar equipos en DB | 💥 **MVP COMPLETADO** |
| 🌐 **Vistas** | Filtros en recomendaciones (atributo, especialidad, rango) | 💥 **MVP COMPLETADO** |
| 🌐 **URLs** | Nueva ruta `/equipos/guardar/` | 🔗 Enrutamiento |
| 🧠 **Motor** | `required_attribute` y `required_specialty` en `get_best_teams()` | 🔍 Filtrado backend |
| 🎨 **CSS** | 6 archivos CSS externalizados (`main.css` 554 líneas) | 🧹 Código limpio |
| 🎨 **JS** | 7 archivos JS externalizados (builder, catalog, main, toggle-images) | 🧹 Código limpio |
| 🌍 **i18n** | Sistema multi-idioma completo (ES + EN, ~230 traducciones c/u) | 🌐 Internacionalización |
| 🌍 **i18n** | `data-i18n` en templates, `i18n-init.js`, `i18n-game.js` | 🔧 Infraestructura |
| 🎨 **Templates** | Barra de filtros en recommendations.html | 🎯 UX mejorada |
| 🎨 **Templates** | Botón "Guardar Equipo" con formulario POST | 💾 Persistencia |
| 🎨 **Templates** | Equipos guardados visibles en collection.html | 👁️ Visibilidad |
| 📦 **Datos** | 6 scripts Python para scraping de datos Prydwen | 🤖 Automatización |
| 📦 **Datos** | `media/icons/` para iconos | 🖼️ Assets |
| 💾 **Backups** | 9 backups completos del proyecto | 🛡️ Seguridad |

---

*Documento generado en base al análisis completo del código fuente del proyecto.*  
*Última actualización: 29 de Junio 2026 — Progreso general estimado: ~95% — ✅ MVP COMPLETADO*
