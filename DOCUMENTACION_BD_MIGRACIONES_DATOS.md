# 🗄️ Documentación de Base de Datos, Migraciones y Datos — ZZZ Smart Squad Builder

> **Proyecto:** ZZZ Smart Squad Builder & Synergy Recommender  
> **Propósito:** Documentar técnicamente la estructura de datos, migraciones, fixtures, cronograma de desarrollo y el motor de sinergias del proyecto.

---

## 📑 Índice

1. [Arquitectura de Base de Datos](#1-arquitectura-de-base-de-datos)
2. [Modelos de Datos — Detalle Completo](#2-modelos-de-datos--detalle-completo)
3. [Migraciones](#3-migraciones)
4. [Fixtures y Datos Semilla](#4-fixtures-y-datos-semilla)
5. [Cronograma de Desarrollo (Changelog)](#5-cronograma-de-desarrollo-changelog)
6. [Motor de Sinergias — Algoritmo de Puntuación](#6-motor-de-sinergias--algoritmo-de-puntuación)
7. [Comandos Útiles](#7-comandos-útiles)
8. [Diagrama de Relaciones (ER)](#8-diagrama-de-relaciones-er)

---

## 1. Arquitectura de Base de Datos

### Sistema Gestor

| Entorno | Motor | Archivo |
|---------|-------|---------|
| **Desarrollo** | SQLite3 | `db.sqlite3` |
| **Producción** | PostgreSQL (planeado) | — |

### Esquema General

El proyecto define **6 modelos** propios + **1 modelo integrado de Django** (`auth.User`):

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                   MODELOS PROPIOS (teambuilder)                             │
├───────────┬───────────┬───────────┬───────────┬───────────┬────────────────┤
│  Faction  │ Attribute │ Specialty │   Agent   │UserCharact│     Team       │
│           │           │           │           │   er      │                │
│  (catálogo)│ (catálogo)│ (catálogo)│ (principal)│(intermedia)│ (guardado)    │
└───────────┴───────────┴───────────┴─────┬─────┴─────┬─────┴───────┬────────┘
                                          │           │              │
                                          ▼           ▼              ▼
                                   ┌───────────────────────────────────┐
                                   │         auth.User (Django)        │
                                   └───────────────────────────────────┘
```

### Total de Tablas

| Tabla | Tipo | Registros (semilla) |
|-------|------|---------------------|
| `teambuilder_faction` | Propia | 9 |
| `teambuilder_attribute` | Propia | 6 |
| `teambuilder_specialty` | Propia | 6 |
| `teambuilder_agent` | Propia | 33 |
| `teambuilder_usercharacter` | Propia (intermedia) | 0 (dinámico) |
| `teambuilder_team` | Propia | 0 (dinámico) |
| `auth_user` | Django nativo | 0 (dinámico) |

---

## 2. Modelos de Datos — Detalle Completo

### 2.1 `Faction` — Facción

Representa las facciones/grupos del juego a los que pertenecen los agentes.

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `id` | `BigAutoField` | PK, auto-increment | Identificador único |
| `name` | `CharField(max_length=100)` | `unique=True`, NOT NULL | Nombre de la facción (ej. "Cunning Hares") |
| `description` | `TextField(blank=True)` | Opcional | Descripción extendida de la facción |

**Método:** `__str__()` → `self.name`

**Datos semilla:** 9 facciones (Cunning Hares, Belobog, Victoria Housekeeping, Sons of Calydon, CIST, Section 6, Obol Squad, Stars of Lyra, Yunkui Summit).

---

### 2.2 `Attribute` — Atributo Elemental

Representa los elementos/atributos del juego (Fire, Electric, Ice, Physical, Ether, Auric Ink).

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `id` | `BigAutoField` | PK, auto-increment | Identificador único |
| `name` | `CharField(max_length=50)` | `unique=True`, NOT NULL | Nombre del atributo (ej. "Fire") |

**Método:** `__str__()` → `self.name`

**Datos semilla:** 6 atributos (Fire, Electric, Ice, Physical, Ether, Auric Ink).

> ⚠️ **Nota:** "Auric Ink" es un atributo introducido en la versión 2.0 del juego, asociado a la facción Yunkui Summit y la mecánica Rupture.

---

### 2.3 `Specialty` — Especialidad/Rol

Representa los roles o especialidades de los agentes (Attack, Stun, Anomaly, Support, Defense, Rupture).

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `id` | `BigAutoField` | PK, auto-increment | Identificador único |
| `name` | `CharField(max_length=50)` | `unique=True`, NOT NULL | Nombre de la especialidad (ej. "Attack") |

**Método:** `__str__()` → `self.name`

**Datos semilla:** 6 especialidades (Attack, Stun, Anomaly, Support, Defense, Rupture).

> ⚠️ **Nota:** "Rupture" es una especialidad introducida en la versión 2.0, actualmente solo asociada al agente Yixuan.

---

### 2.4 `Agent` — Agente (Modelo Principal)

Modelo central del proyecto. Representa un agente jugable de *Zenless Zone Zero*.

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `id` | `BigAutoField` | PK, auto-increment | Identificador único |
| `name` | `CharField(max_length=100)` | NOT NULL | Nombre del agente |
| `rank` | `CharField(max_length=1)` | `choices=[('S','S'), ('A','A')]` | Rareza del agente |
| `faction` | `ForeignKey(Faction)` | `on_delete=CASCADE`, `related_name='agents'` | Facción a la que pertenece |
| `attribute` | `ForeignKey(Attribute)` | `on_delete=CASCADE`, `related_name='agents'` | Atributo elemental |
| `specialty` | `ForeignKey(Specialty)` | `on_delete=CASCADE`, `related_name='agents'` | Rol/especialidad |
| `image` | `ImageField(upload_to=agent_image_path)` | `blank=True, null=True` | Imagen del agente (archivo local) |
| `image_url` | `URLField(blank=True, default='')` | Opcional | URL externa de imagen |
| `additional_ability_requirements` | `JSONField(default=list, blank=True)` | — | Condiciones para activar la Additional Ability |
| `ability_description` | `CharField(max_length=200, blank=True, default='')` | — | Descripción del buff de la pasiva |

#### `additional_ability_requirements` — Formato del JSONField

El campo almacena una lista de condiciones (strings) que determinan si la Additional Ability del agente se activa. Formatos soportados:

| Valor | Significado |
|-------|-------------|
| `"same_faction"` | Al menos 1 aliado comparte la misma facción |
| `"same_attribute"` | Al menos 1 aliado comparte el mismo atributo |
| `"specialty:X"` | Al menos 1 aliado tiene la especialidad X (ej. `"specialty:Support"`) |

Ejemplo real (Zhu Yuan):
```json
["same_faction", "specialty:Support"]
```
Esto significa que Zhu Yuan activa su pasiva si tiene un aliado de la misma facción (CIST) **O** un aliado con especialidad Support.

Si un agente no tiene este campo definido, el sistema usa un **fallback genérico**: `["same_faction", "same_attribute"]`.

#### `agent_image_path()` — Función de Upload

Genera la ruta de almacenamiento de imágenes:
```
agents/{nombre_normalizado}{ext}
```

**Normalización:** minúsculas → eliminar acentos → espacios a guiones bajos → solo alfanuméricos + guiones bajos.

**Ejemplo:** "Von Lycaon" → `agents/von_lycaon.jpg`

**Método:** `__str__()` → `"{name} ({rank})"` (ej. "Ellen Joe (S)")

**Datos semilla:** 33 agentes (versiones 1.0 a 2.0).

---

### 2.5 `UserCharacter` — Personajes del Usuario (Tabla Intermedia)

Relaciona usuarios con agentes para gestionar la colección personal. Reemplaza el concepto de `UserAgent` de diseños anteriores.

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `id` | `BigAutoField` | PK, auto-increment | Identificador único |
| `user` | `ForeignKey(User)` | `on_delete=CASCADE`, `related_name='inventory'` | Usuario propietario |
| `agent` | `ForeignKey(Agent)` | `on_delete=CASCADE` | Agente en la colección |
| `owned` | `BooleanField(default=False)` | NOT NULL | Indica si el usuario posee al agente |

**Meta:**
- `unique_together = ('user', 'agent')` — No permite duplicados (un usuario no puede tener el mismo agente registrado dos veces).

**Método:** `__str__()` → `"{username} - {agent_name} (Owned/Not Owned)"`

**Particularidades:**
- Se crea un registro por cada agente que el usuario marca como "poseído".
- Si el usuario desmarca un agente, el registro se actualiza a `owned=False` (no se elimina).
- Los registros con `owned=False` existen pero no se consideran en recomendaciones.

---

### 2.6 `Team` — Equipos Guardados por el Usuario

Permite a los usuarios guardar combinaciones de agentes como equipos.

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `id` | `BigAutoField` | PK, auto-increment | Identificador único |
| `user` | `ForeignKey(User)` | `on_delete=CASCADE`, `related_name='saved_teams'` | Usuario propietario |
| `name` | `CharField(max_length=100)` | NOT NULL | Nombre del equipo |
| `agents` | `ManyToManyField(Agent)` | `related_name='teams'` | Agentes en el equipo (hasta 3) |
| `created_at` | `DateTimeField(auto_now_add=True)` | — | Fecha de creación (automática) |

**Método:** `__str__()` → `"{name} (by {username})"`

> ⚠️ **Estado:** El modelo existe y está migrado, pero **no hay vista ni template** implementados para guardar equipos desde la UI. Es funcional vía Django Admin.

---

## 3. Migraciones

### 3.1 Historial de Migraciones

| Archivo | Fecha | Descripción | Modelos Creados |
|---------|-------|-------------|-----------------|
| `teambuilder/migrations/0001_initial.py` | 2026-06-23 18:24 | Migración inicial | Faction, Attribute, Specialty, Agent, UserCharacter, Team |

### 3.2 Detalle de la Migración Inicial

```python
# Dependencias
dependencies = [
    migrations.swappable_dependency(settings.AUTH_USER_MODEL),
]

# Operaciones (orden de creación):
# 1. CreateModel: Attribute
# 2. CreateModel: Faction
# 3. CreateModel: Specialty
# 4. CreateModel: Agent (con FKs a Faction, Attribute, Specialty)
# 5. CreateModel: Team (con FK a User + M2M a Agent)
# 6. CreateModel: UserCharacter (con FK a User + FK a Agent)
#    - unique_together = (user, agent)
```

**Notas sobre el orden:**
1. Primero se crean las tablas catálogo (Faction, Attribute, Specialty) porque son referenciadas por Agent.
2. Luego Agent, que es referenciado por UserCharacter y Team.
3. Finalmente UserCharacter y Team.

### 3.3 Comandos de Migración

```bash
# Crear nuevas migraciones (detecta cambios en models.py)
python manage.py makemigrations

# Aplicar migraciones pendientes
python manage.py migrate

# Ver el estado de las migraciones
python manage.py showmigrations

# Ver SQL que ejecutará una migración (sin aplicarla)
python manage.py sqlmigrate teambuilder 0001

# Revertir todas las migraciones de teambuilder
python manage.py migrate teambuilder zero

# Revertir a una migración específica
python manage.py migrate teambuilder 0001
```

### 3.4 Migraciones Futuras Planificadas

| Migración | Cambio Previsto | Prioridad |
|-----------|-----------------|-----------|
| `0002_*` | Agregar campo `element_preference` a Team | 🟡 Baja |
| `0003_*` | Agregar campos `is_active` a Agent para desactivar agentes | 🔴 Alta |

---

## 4. Fixtures y Datos Semilla

El proyecto cuenta con **2 archivos de fixtures**:

### 4.1 `teambuilder/fixtures/zzz_fixtures.json` — Fixture Original (Obsoleto)

| Contenido | Cantidad |
|-----------|----------|
| Atributos | 6 (Fire, Electric, Ice, Physical, Ether, **Auric Ink**) |
| Especialidades | 6 (Attack, Stun, Anomaly, Support, Defense, **Rupture**) |
| Facciones | 9 (Cunning Hares, Belobog, Victoria Housekeeping, Sons of Calydon, CIST, Section 6, Obol Squad, Stars of Lyra, Yunkui Summit) |
| Agentes | ❌ **No incluye agentes** |

> ⚠️ Este fixture contiene SOLO datos de catálogo (atributos, especialidades, facciones). No incluye agentes.

### 4.2 `teambuilder/fixtures/agents_seed.json` — Fixture de Agentes (Principal)

Contiene **33 agentes** organizados por versión de lanzamiento:

#### Versión 1.0 — Agentes de Lanzamiento (16)

| PK | Nombre | Rango | Facción | Atributo | Especialidad |
|----|--------|-------|---------|----------|-------------|
| 1 | Anby Demara | A | Cunning Hares | Electric | Stun |
| 2 | Nicole Demara | A | Cunning Hares | Ether | Support |
| 3 | Nekomata | S | Cunning Hares | Physical | Attack |
| 4 | Billy Kid | A | Cunning Hares | Physical | Attack |
| 5 | Anton Ivanov | A | Belobog | Electric | Attack |
| 6 | Ben Bigger | A | Belobog | Fire | Defense |
| 7 | Grace Howard | S | Belobog | Electric | Anomaly |
| 8 | Koleda Belobog | S | Belobog | Fire | Stun |
| 9 | Ellen Joe | S | Victoria Housekeeping | Ice | Attack |
| 10 | Von Lycaon | S | Victoria Housekeeping | Ice | Stun |
| 11 | Corin Wickes | A | Victoria Housekeeping | Physical | Attack |
| 12 | Rina | S | Victoria Housekeeping | Electric | Support |
| 13 | Zhu Yuan | S | CIST | Ether | Attack |
| 14 | Qingyi | S | CIST | Electric | Stun |
| 15 | Seth Lowell | A | CIST | Electric | Defense |
| 16 | Jane Doe | S | CIST | Physical | Anomaly |

#### Versión 1.1 (3 agentes)

| PK | Nombre | Rango | Facción | Atributo | Especialidad |
|----|--------|-------|---------|----------|-------------|
| 17 | Soldier 11 | S | Obol Squad | Fire | Attack |
| 18 | Piper Wheel | A | Sons of Calydon | Physical | Anomaly |
| 19 | Lucy | A | Sons of Calydon | Fire | Support |

#### Versión 1.2 (3 agentes)

| PK | Nombre | Rango | Facción | Atributo | Especialidad |
|----|--------|-------|---------|----------|-------------|
| 20 | Burnice White | S | Sons of Calydon | Fire | Anomaly |
| 21 | Caesar King | S | Sons of Calydon | Physical | Defense |

#### Versión 1.3 (3 agentes)

| PK | Nombre | Rango | Facción | Atributo | Especialidad |
|----|--------|-------|---------|----------|-------------|
| 22 | Yanagi | S | Section 6 | Electric | Anomaly |
| 23 | Lighter | S | Sons of Calydon | Fire | Stun |
| 24 | Pulchra Fellini | A | Sons of Calydon | Physical | Stun |

#### Versión 1.4 (2 agentes)

| PK | Nombre | Rango | Facción | Atributo | Especialidad |
|----|--------|-------|---------|----------|-------------|
| 25 | Miyabi | S | Section 6 | Ice | Anomaly |
| 26 | Soukaku | A | Section 6 | Ice | Support |

#### Versión 1.5 (2 agentes)

| PK | Nombre | Rango | Facción | Atributo | Especialidad |
|----|--------|-------|---------|----------|-------------|
| 27 | Astra Yao | S | Stars of Lyra | Ether | Support |
| 28 | Evelyn Chevalier | S | Stars of Lyra | Fire | Attack |

#### Versión 1.6 (2 agentes)

| PK | Nombre | Rango | Facción | Atributo | Especialidad |
|----|--------|-------|---------|----------|-------------|
| 29 | Trigger | S | Obol Squad | Electric | Stun |
| 30 | Harumasa | S | Section 6 | Electric | Attack |

#### Versión 2.0 (3 agentes)

| PK | Nombre | Rango | Facción | Atributo | Especialidad |
|----|--------|-------|---------|----------|-------------|
| 31 | Yixuan | S | Yunkui Summit | Auric Ink | Rupture |
| 32 | Ju Fufu | S | Yunkui Summit | Fire | Stun |
| 33 | Pan Yinhu | A | Yunkui Summit | Physical | Defense |

### 4.3 Comandos para Cargar Datos

```bash
# Cargar TODO (catálogo + agentes) — ORDEN CRÍTICO
python manage.py loaddata teambuilder/fixtures/zzz_fixtures.json
python manage.py loaddata teambuilder/fixtures/agents_seed.json

# Verificar carga
python manage.py shell -c "from teambuilder.models import *; print(f'Agentes: {Agent.objects.count()}'); print(f'Facciones: {Faction.objects.count()}'); print(f'Atributos: {Attribute.objects.count()}'); print(f'Especialidades: {Specialty.objects.count()}')"
```

> ⚠️ **El orden de carga es IMPORTANTE:** primero `zzz_fixtures.json` (atributos, especialidades, facciones) y luego `agents_seed.json` (agentes), porque los agentes tienen FKs a los catálogos.

### 4.4 Limpieza y Recarga Completa

```bash
# Opción 1: Borrar datos y recargar (desde la shell de Django)
python manage.py shell -c "
from teambuilder.models import *
UserCharacter.objects.all().delete()
Team.objects.all().delete()
Agent.objects.all().delete()
Faction.objects.all().delete()
Attribute.objects.all().delete()
Specialty.objects.all().delete()
"

# Opción 2: Resetear migraciones y recargar (más drástico)
python manage.py migrate teambuilder zero
python manage.py migrate teambuilder
python manage.py loaddata teambuilder/fixtures/zzz_fixtures.json
python manage.py loaddata teambuilder/fixtures/agents_seed.json
```

---

## 5. Cronograma de Desarrollo (Changelog)

### 📅 Junio 2026 — Sprint 1: Fundación

| Fecha | Hito | Descripción |
|-------|------|-------------|
| 2026-06-23 | 🏗️ Migración inicial | Creación de los 6 modelos + `auth.User`. |
| 2026-06-23 | 🌱 Fixtures v1 | Primer fixture (`zzz_fixtures.json`) con 6 atributos, 6 especialidades, 9 facciones. |
| 2026-06-24 | 🧠 Motor de Sinergias v1 | Implementación inicial de `get_best_teams()` con sinergia pasiva + balance de roles. |
| 2026-06-24 | 🌐 Vistas CRUD | Implementación de vistas: catálogo, simulador, colección, recomendador, auth. |
| 2026-06-24 | 🎨 Templates base | Creación de `base.html` con diseño ciberpunk y todas las plantillas. |

### 📅 Junio 2026 — Sprint 2: Agentes y Refinamiento

| Fecha | Hito | Descripción |
|-------|------|-------------|
| 2026-06-25 | 🌱 Fixtures v2 (agentes) | Creación de `agents_seed.json` con 33 agentes de v1.0 a v2.0. |
| 2026-06-25 | ⚡ Additional Ability | Implementación de condiciones compuestas: `same_faction`, `same_attribute`, `specialty:X`. |
| 2026-06-25 | 🔄 Sistema Disorder | Evaluación de sinergia Anomaly con detección de Disorder y Mono-Anomalía. |
| 2026-06-25 | 📊 Puntuación avanzada | Sistema de puntuación: 15 pts por pasiva, 10 pts por Stun, 7 pts por DPS, 10 pts Disorder, 5 pts Mono-Anomalía, penalización por roles repetidos. |
| 2026-06-25 | 🗂️ Admin completo | Registro de todos los modelos en el panel admin con filtros, búsqueda y `list_editable`. |

### 🗺️ Roadmap — Próximos Sprints

| Sprint | Descripción | Estado |
|--------|-------------|--------|
| Sprint 3 | Filtros en recomendaciones (elemento + modo de juego) | 🔜 Pendiente |
| Sprint 4 | Guardar equipos desde recomendaciones (vista `save_team`) | 🔜 Pendiente |
| Sprint 5 | Tests unitarios e integración | 🔜 Pendiente |
| Sprint 6 | Migración a PostgreSQL y variables de entorno | 🔜 Pendiente |
| Sprint 7 | Imágenes reales de agentes en `media/` | 🔜 Pendiente |

---

## 6. Motor de Sinergias — Algoritmo de Puntuación

### 6.1 Arquitectura del Algoritmo

El motor está implementado en `teambuilder/utils.py` y consta de las siguientes funciones:

```
get_best_teams(available_agents, top_n=5)
├── _evaluate_additional_ability(agent, teammates)
│   └── _condition_met(condition, agent, teammates)
├── _evaluate_role_balance(agents)
├── _evaluate_anomaly_synergy(agents)
└── _evaluate_mono_attribute(agents)
```

### 6.2 Sistema de Puntuación (POINTS)

```python
POINTS = {
    "additional_ability": 15,   # Por cada pasiva de agente activada (máx 45)
    "role_stun_present": 10,    # Hay al menos 1 Stun en el equipo
    "role_dps_present": 7,      # Hay Attack o Anomaly (daño)
    "disorder_bonus": 10,       # 2+ Anomalías de DISTINTO atributo (Disorder)
    "mono_anomaly_bonus": 5,    # 2+ Anomalías del MISMO atributo
    "mono_attribute": 5,        # Los 3 agentes comparten atributo
}
```

**Puntaje máximo teórico:** 77 pts (3 pasivas activas + Stun + DPS + Disorder + Mono-attribute)

### 6.3 Penalizaciones

| Condición | Penalización | Motivo |
|-----------|-------------|--------|
| 3 agentes del mismo rol (excepto Anomaly) | −12 pts | Evita equipos de 3 Attack o 3 Support |

### 6.4 Criterios de Desempate (Ordenamiento)

1. `total_score` descendente
2. `active_abilities_count` descendente (más pasivas activas)
3. `s_rank_count` descendente (más agentes de rango S)

### 6.5 Evaluación de Additional Ability

Cada agente tiene una lista de condiciones en `additional_ability_requirements`. La lógica:

1. Si la lista está vacía/ausente → usa fallback: `["same_faction", "same_attribute"]`
2. Evalúa cada condición como OR (basta que UNA se cumpla):
   - `"same_faction"` → ¿algún aliado tiene el mismo `faction_id`?
   - `"same_attribute"` → ¿algún aliado tiene el mismo `attribute_id`?
   - `"specialty:X"` → ¿algún aliado tiene `specialty.name == X`?
3. Retorna `{"active": True/False, "met_condition": "...", "requirements": [...]}`

### 6.6 Evaluación de Sinergia Anomaly

| Condición | Tipo detectado | Puntos |
|-----------|---------------|--------|
| 2+ agentes Anomaly con atributos DIFERENTES | `disorder_setup` | 10 pts |
| 2+ agentes Anomaly con el MISMO atributo | `mono_anomaly` | 5 pts |
| Menos de 2 agentes Anomaly | `inactive` | 0 pts |

### 6.7 Evaluación de Mono-Atributo

- `True` si los 3 agentes comparten el mismo `attribute_id`
- Bonus: +5 pts

### 6.8 Wrapper para Simulador Manual

```python
def evaluate_team(agents: list) -> dict:
    """Wrapper para el simulador manual. Llama a get_best_teams con top_n=1."""
    if len(agents) != 3:
        return None
    result = get_best_teams(agents, top_n=1)
    return result[0] if result else None
```

---

## 7. Comandos Útiles

### Gestión de Base de Datos

```bash
# Migraciones
python manage.py makemigrations              # Crear migraciones
python manage.py migrate                      # Aplicar migraciones
python manage.py migrate teambuilder          # Migrar solo la app teambuilder
python manage.py showmigrations               # Ver estado de migraciones

# Carga de datos (orden IMPORTANTE)
python manage.py loaddata teambuilder/fixtures/zzz_fixtures.json        # Catálogos
python manage.py loaddata teambuilder/fixtures/agents_seed.json         # Agentes

# Reset completo
python manage.py migrate teambuilder zero     # Revertir todo
python manage.py migrate teambuilder          # Reaplicar migración
```

### Verificación de Datos

```bash
# Consola interactiva
python manage.py shell

# Consultas de verificación
python manage.py shell -c "
from teambuilder.models import *
print(f'Agentes: {Agent.objects.count()}')
print(f'Facciones: {Faction.objects.count()}')
print(f'Atributos: {Attribute.objects.count()}')
print(f'Especialidades: {Specialty.objects.count()}')
for a in Agent.objects.select_related('faction', 'attribute', 'specialty').all():
    print(f'  {a.name} ({a.rank}) - {a.faction} - {a.attribute} - {a.specialty}')
"
```

### Administración

```bash
python manage.py createsuperuser              # Crear superusuario admin
python manage.py runserver                    # Servidor de desarrollo
```

---

## 8. Diagrama de Relaciones (ER)

### Texto Plano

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
┌─────────────────────────────────────────────────────────────────────┐
│                         Agent                                       │
├─────────────────────────────────────────────────────────────────────┤
│ id (PK)                                                              │
│ name (CharField)                                                     │
│ rank (CharField 'S'/'A')                                             │
│ faction_id (FK → Faction)                                            │
│ attribute_id (FK → Attribute)                                        │
│ specialty_id (FK → Specialty)                                        │
│ image (ImageField, nullable)                                         │
│ image_url (URLField, blank)                                          │
│ additional_ability_requirements (JSONField)                          │
│ ability_description (CharField)                                      │
└──────┬──────────────────────────────────────────────────────────────┘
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
           │  M2M (tabla intermedia automática)
           ▼
┌──────────────────────────────────┐
│             Agent                │
└──────────────────────────────────┘
```

---

## 📌 Notas Técnicas Adicionales

### Rendimiento (N+1 Queries)

Todas las vistas que listan agentes usan `select_related('faction', 'attribute', 'specialty')` para evitar el problema N+1 en consultas. Esto aplica a:
- `agent_catalog()`
- `guest_simulator()`
- `automated_recommendation()`
- `user_collection()`

### Estrategia de Actualización de Colección

La vista `agent_catalog()` usa un **algoritmo de diferencias (Delta)** para actualizar la colección:
1. Calcula `to_add = incoming_ids - current_owned_ids`
2. Calcula `to_remove = current_owned_ids - incoming_ids`
3. Solo aplica cambios en los IDs que cambiaron

Esto es más eficiente que la estrategia anterior de "borrar y reescribir todo".

### JSONField vs Tablas Separadas

Se eligió `JSONField` para `additional_ability_requirements` en lugar de una tabla independiente porque:
- Las condiciones son específicas de cada agente y no se reutilizan
- El volumen de datos es pequeño (2-4 condiciones por agente)
- Simplifica la estructura de la base de datos
- Más fácil de serializar en fixtures

---

*Documento generado el 25 de junio de 2026*  
*Basado en el análisis completo del código fuente del proyecto ZZZ Smart Squad Builder*