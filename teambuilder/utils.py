import logging
from itertools import combinations

logger = logging.getLogger(__name__)

# Configurar nivel de logging para depuración
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


# ---------------------------------------------------------------------------
# Constantes de puntuación (modificar aquí si balanceas el sistema)
# ---------------------------------------------------------------------------

POINTS = {
    "additional_ability": 15,   # Pasiva de agente activada
    "role_stun_present": 10,    # Hay al menos un Stun en el equipo
    "role_dps_present": 7,      # Hay Attack o Anomaly cubriendo daño
    "disorder_bonus": 10,       # Reacción Disorder perfecta (2+ Anomalías de DISTINTO atributo) ⚡
    "mono_anomaly_bonus": 5,    # 2+ Anomalías del mismo atributo (Acumulación rápida)
    "mono_attribute": 5,        # Los 3 agentes comparten atributo (bonus extra)
}


# ---------------------------------------------------------------------------
# Helpers defensivos para leer relaciones que pueden venir incompletas
# ---------------------------------------------------------------------------

def _specialty_name(agent) -> str:
    """Devuelve el nombre de specialty del agente, o '' si falta el dato."""
    specialty = getattr(agent, "specialty", None)
    return getattr(specialty, "name", "") or ""


def _faction_id(agent):
    return getattr(agent, "faction_id", None)


def _attribute_id(agent):
    return getattr(agent, "attribute_id", None)


def _agent_name(agent) -> str:
    """Devuelve el nombre del agente de forma segura."""
    return getattr(agent, "name", "Unknown")


# ---------------------------------------------------------------------------
# Función de validación de datos del agente (NUEVA)
# ---------------------------------------------------------------------------

def _validate_agent_data(agent, agent_index: int = 0) -> dict:
    """Valida la integridad de datos del agente y reporta deficiencias."""
    name = _agent_name(agent)
    agent_id = getattr(agent, "id", "?")
    
    validation = {
        "agent_name": name,
        "agent_id": agent_id,
        "has_specialty": hasattr(agent, "specialty") and agent.specialty is not None,
        "specialty_value": _specialty_name(agent),
        "has_faction_id": _faction_id(agent) is not None,
        "faction_id_value": _faction_id(agent),
        "has_attribute_id": _attribute_id(agent) is not None,
        "attribute_id_value": _attribute_id(agent),
        "has_requirements": hasattr(agent, "additional_ability_requirements") and agent.additional_ability_requirements is not None,
        "requirements_value": getattr(agent, "additional_ability_requirements", None),
        "rank": getattr(agent, "rank", "Unknown"),
    }
    
    # Reportar deficiencias
    issues = []
    
    if not validation["has_specialty"]:
        issues.append("sin specialty")
    
    if not validation["has_faction_id"]:
        issues.append("sin faction_id")
    
    if not validation["has_attribute_id"]:
        issues.append("sin attribute_id")
    
    if not validation["has_requirements"]:
        issues.append("sin additional_ability_requirements")
    
    if issues:
        logger.warning(
            f"⚠️ AGENTE #{agent_index} '{name}' (id={agent_id}): {', '.join(issues)}"
        )
    else:
        logger.info(
            f"✓ AGENTE #{agent_index} '{name}' (id={agent_id}): DATOS COMPLETOS"
        )
    
    return validation


# ---------------------------------------------------------------------------
# Evaluador de condición individual (MEJORADO)
# ---------------------------------------------------------------------------

def _condition_met(condition: str, agent, teammates: list) -> bool:
    """Evalúa si una condición de Additional Ability se cumple con los compañeros."""
    agent_name = _agent_name(agent)
    
    if condition == "same_faction":
        agent_faction = _faction_id(agent)
        if agent_faction is None:
            logger.debug(f"  ✗ '{agent_name}': sin faction_id, condición 'same_faction' NO se cumple")
            return False
        
        result = any(_faction_id(t) == agent_faction for t in teammates)
        if result:
            logger.debug(f"  ✓ '{agent_name}': encontró aliado con faction_id={agent_faction}")
        else:
            logger.debug(f"  ✗ '{agent_name}': ningún aliado con faction_id={agent_faction}")
        return result

    if condition == "same_attribute":
        agent_attr = _attribute_id(agent)
        if agent_attr is None:
            logger.debug(f"  ✗ '{agent_name}': sin attribute_id, condición 'same_attribute' NO se cumple")
            return False
        
        result = any(_attribute_id(t) == agent_attr for t in teammates)
        if result:
            logger.debug(f"  ✓ '{agent_name}': encontró aliado con attribute_id={agent_attr}")
        else:
            logger.debug(f"  ✗ '{agent_name}': ningún aliado con attribute_id={agent_attr}")
        return result

    if condition.startswith("specialty:"):
        required_specialty = condition.split(":", 1)[1].strip()
        result = any(_specialty_name(t) == required_specialty for t in teammates)
        if result:
            logger.debug(f"  ✓ '{agent_name}': encontró aliado con specialty '{required_specialty}'")
        else:
            logger.debug(f"  ✗ '{agent_name}': ningún aliado con specialty '{required_specialty}'")
        return result

    logger.warning(
        f"⚠️ Condición desconocida '{condition}' en additional_ability_requirements de '{agent_name}' (id={getattr(agent, 'id', '?')})"
    )
    return False


# ---------------------------------------------------------------------------
# Evaluador de Additional Ability por agente (MEJORADO)
# ---------------------------------------------------------------------------

def _evaluate_additional_ability(agent, teammates: list) -> dict:
    """Determina si el agente activa su Additional Ability."""
    agent_name = _agent_name(agent)
    requirements = getattr(agent, "additional_ability_requirements", None)
    used_fallback = False

    if not requirements:
        requirements = ["same_faction", "same_attribute"]
        used_fallback = True
        logger.warning(
            f"⚠️ '{agent_name}' (id={getattr(agent, 'id', '?')}) sin additional_ability_requirements definidos. "
            f"Usando FALLBACK genérico: {requirements}"
        )

    logger.debug(f"  Evaluando '{agent_name}' con requerimientos: {requirements}")
    teammates_names = [_agent_name(t) for t in teammates]
    logger.debug(f"    Compañeros: {teammates_names}")

    for condition in requirements:
        if _condition_met(condition, agent, teammates):
            logger.debug(f"    ✅ '{agent_name}' ACTIVA pasiva por condición: '{condition}'")
            return {
                "active": True,
                "met_condition": condition,
                "requirements": requirements,
                "used_fallback": used_fallback,
            }

    logger.debug(f"    ❌ '{agent_name}' NO activa pasiva. Ninguna condición se cumple.")
    
    return {
        "active": False,
        "met_condition": None,
        "requirements": requirements,
        "used_fallback": used_fallback,
    }


# ---------------------------------------------------------------------------
# Evaluadores de sinergias de equipo
# ---------------------------------------------------------------------------

def _evaluate_role_balance(agents: list) -> dict:
    """Evalúa la cobertura de roles básicos del equipo."""
    specialties = [_specialty_name(a) for a in agents]

    has_stun = "Stun" in specialties
    has_dps = "Attack" in specialties or "Anomaly" in specialties

    return {
        "has_stun": has_stun,
        "has_dps": has_dps,
        "specialties": specialties,
    }


def _evaluate_anomaly_synergy(agents: list) -> dict:
    """
    Evalúa sinergia de Anomaly adaptada fielmente al sistema Disorder de ZZZ.
    """
    anomaly_agents = [a for a in agents if _specialty_name(a) == "Anomaly"]

    if len(anomaly_agents) < 2:
        return {"active": False, "type": None, "count": len(anomaly_agents)}

    attributes = [_attribute_id(a) for a in anomaly_agents if _attribute_id(a) is not None]
    
    # Si tenemos anomalías pero perdieron sus atributos por seguridad, salimos limpio
    if len(attributes) < 2:
        return {"active": False, "type": None, "count": len(anomaly_agents)}

    # Si todos los atributos son iguales en el set, es Mono-Anomalía. Si varían, es un Setup de Disorder.
    all_same = len(set(attributes)) == 1

    return {
        "active": True,
        "type": "mono_anomaly" if all_same else "disorder_setup",
        "count": len(anomaly_agents),
    }


def _evaluate_mono_attribute(agents: list) -> bool:
    """True si los 3 agentes comparten el mismo atributo elemental."""
    attributes = [_attribute_id(a) for a in agents]
    if any(attr is None for attr in attributes):
        return False
    return len(set(attributes)) == 1


# ---------------------------------------------------------------------------
# Función principal: get_best_teams
# ---------------------------------------------------------------------------

def get_best_teams(available_agents, top_n: int = 5,
                   required_attribute: str = None,
                   required_specialty: str = None) -> list:
    """
    Genera, puntúa y ordena jerárquicamente combinaciones óptimas de 3 agentes.
    Versión mejorada con validación exhaustiva de datos.
    """
    agents_list = list(available_agents)

    if len(agents_list) < 3:
        logger.error(f"❌ No hay suficientes agentes ({len(agents_list)} < 3)")
        return []

    logger.info(f"\n{'='*80}")
    logger.info(f"INICIANDO EVALUACIÓN DE EQUIPOS")
    logger.info(f"Total de agentes disponibles: {len(agents_list)}")
    logger.info(f"{'='*80}\n")

    # --- FASE 1: VALIDAR INTEGRIDAD DE DATOS ---
    logger.info("FASE 1: Validando integridad de datos de agentes...")
    logger.info("-" * 80)
    
    validations = []
    for idx, agent in enumerate(agents_list):
        validation = _validate_agent_data(agent, idx)
        validations.append(validation)
    
    logger.info("-" * 80)
    logger.info(f"Validación completada. {len(agents_list)} agentes revisados.\n")

    scored_teams = []

    # --- FASE 2: GENERAR Y EVALUAR COMBINACIONES ---
    logger.info("FASE 2: Generando y evaluando combinaciones de 3 agentes...")
    logger.info("-" * 80)
    
    combination_count = 0
    
    for combo in combinations(agents_list, 3):
        combination_count += 1
        agent_a, agent_b, agent_c = combo
        team_names = [_agent_name(a) for a in combo]

        # --- FILTRO DE USUARIO: saltar combinaciones que no cumplen los criterios ---
        if required_attribute:
            attr_names = [getattr(getattr(a, 'attribute', None), 'name', '') for a in combo]
            if required_attribute not in attr_names:
                continue

        if required_specialty:
            spec_names = [_specialty_name(a) for a in combo]
            if required_specialty not in spec_names:
                continue
        
        logger.info(f"\n[COMBINACIÓN #{combination_count}] Evaluando equipo: {team_names}")
        logger.info(f"  A: {team_names[0]} | B: {team_names[1]} | C: {team_names[2]}")

        # --- Evaluar Additional Ability de cada agente ---
        logger.debug(f"  Evaluando pasivas (Additional Ability)...")
        ability_a = _evaluate_additional_ability(agent_a, [agent_b, agent_c])
        ability_b = _evaluate_additional_ability(agent_b, [agent_a, agent_c])
        ability_c = _evaluate_additional_ability(agent_c, [agent_a, agent_b])

        ability_results = [ability_a, ability_b, ability_c]
        active_count = sum(1 for r in ability_results if r["active"])

        # --- Evaluar sinergias de equipo ---
        role_balance = _evaluate_role_balance(list(combo))
        anomaly_synergy = _evaluate_anomaly_synergy(list(combo))
        mono_attr = _evaluate_mono_attribute(list(combo))

        logger.debug(f"  Roles: {role_balance['specialties']} | Pasivas activas: {active_count}")
        logger.debug(f"  Sinergia Anomaly: {anomaly_synergy}")
        logger.debug(f"  Mono-atributo: {mono_attr}")

        # --- Calcular puntaje base ---
        score_additional = active_count * POINTS["additional_ability"]
        score_stun = POINTS["role_stun_present"] if role_balance["has_stun"] else 0
        score_dps = POINTS["role_dps_present"] if role_balance["has_dps"] else 0
        score_mono = POINTS["mono_attribute"] if mono_attr else 0

        # Puntuación dinámica basada en la fidelidad de la anomalía calculada
        score_anomaly = 0
        if anomaly_synergy["active"]:
            if anomaly_synergy["type"] == "disorder_setup":
                score_anomaly = POINTS["disorder_bonus"]
            else:
                score_anomaly = POINTS["mono_anomaly_bonus"]

        total = score_additional + score_stun + score_dps + score_anomaly + score_mono

        # --- Ajustes finos / Penalizaciones ocultas ---
        # Penalización drástica si repiten 3 veces el mismo rol (excepto Anomaly que es viable en tríos)
        specialties = role_balance["specialties"]
        penalty = 0
        for spec in set(specialties):
            if specialties.count(spec) == 3 and spec != "Anomaly":
                penalty = 12
                total -= penalty
                logger.debug(f"  ⚠️ PENALIZACIÓN: 3x {spec} (no es viable)")

        # --- Contador de desempate por Rareza (Rango S) ---
        s_rank_count = sum(1 for a in combo if getattr(a, "rank", "") == "S")

        logger.info(
            f"  SCORE: {total} | "
            f"Pasivas: {active_count} | "
            f"Stun: {score_stun} | "
            f"DPS: {score_dps} | "
            f"Anomaly: {score_anomaly} | "
            f"Mono-attr: {score_mono} | "
            f"Rango S: {s_rank_count}"
        )

        scored_teams.append({
            "agents": list(combo),
            "ability_results": ability_results,
            "agent_ability_pairs": list(zip(combo, ability_results)),
            "role_balance": role_balance,
            "anomaly_synergy": anomaly_synergy,
            "mono_attribute": mono_attr,
            "score_breakdown": {
                "additional_abilities": score_additional,
                "role_stun": score_stun,
                "role_dps": score_dps,
                "anomaly": score_anomaly,
                "mono_attribute": score_mono,
            },
            "total_score": total,
            "active_abilities_count": active_count,
            "s_rank_count": s_rank_count,
        })

    logger.info("-" * 80)
    logger.info(f"Total de combinaciones evaluadas: {combination_count}")

    # --- FASE 3: ORDENAR Y FILTRAR RESULTADOS ---
    logger.info("\nFASE 3: Ordenando equipos por puntuación...")
    logger.info("-" * 80)

    # ORDENAMIENTO JERÁRQUICO PERFECTO:
    # 1. Puntaje total descendente -> 2. Más pasivas activas -> 3. Más agentes de Rango S para romper empates estables.
    scored_teams.sort(
        key=lambda t: (t["total_score"], t["active_abilities_count"], t["s_rank_count"]), 
        reverse=True
    )

    # --- MOSTRAR TOP N ---
    top_teams = scored_teams[:top_n]
    
    logger.info(f"\nTOP {len(top_teams)} EQUIPOS RECOMENDADOS:")
    logger.info("-" * 80)
    
    for rank, team in enumerate(top_teams, 1):
        team_names = [_agent_name(a) for a in team["agents"]]
        logger.info(
            f"\n#{rank} - SCORE: {team['total_score']}"
        )
        logger.info(f"  Agentes: {' + '.join(team_names)}")
        logger.info(f"  Pasivas activas: {team['active_abilities_count']}/3")
        logger.info(f"  Desglose: Pasivas={team['score_breakdown']['additional_abilities']}, "
                   f"Stun={team['score_breakdown']['role_stun']}, "
                   f"DPS={team['score_breakdown']['role_dps']}, "
                   f"Anomaly={team['score_breakdown']['anomaly']}, "
                   f"Mono-attr={team['score_breakdown']['mono_attribute']}")
        logger.info(f"  Roles: {team['role_balance']['specialties']}")
        logger.info(f"  Rango S: {team['s_rank_count']}")

    logger.info("-" * 80)
    logger.info(f"{'='*80}\n")

    return top_teams


# ---------------------------------------------------------------------------
# Función de evaluación para simulador manual (MEJORADA)
# ---------------------------------------------------------------------------

def evaluate_team(agents: list) -> dict:
    """
    Wrapper de get_best_teams para el simulador manual.
    Evalúa un equipo específico de 3 agentes.
    """
    if len(agents) != 3:
        logger.error(f"❌ Se requieren exactamente 3 agentes, se proporcionaron {len(agents)}")
        return None

    logger.info("\n" + "="*80)
    logger.info("EVALUACIÓN MANUAL DE EQUIPO ESPECÍFICO")
    logger.info("="*80 + "\n")

    agent_names = [_agent_name(a) for a in agents]
    logger.info(f"Equipo a evaluar: {' + '.join(agent_names)}\n")

    # Validar datos
    for idx, agent in enumerate(agents):
        _validate_agent_data(agent, idx)

    result = get_best_teams(agents, top_n=1)
    
    if result:
        logger.info("\n✅ Evaluación completada exitosamente.\n")
        return result[0]
    else:
        logger.error("\n❌ No se pudo evaluar el equipo.\n")
        return None


# ---------------------------------------------------------------------------
# Función de búsqueda específica de agentes problemáticos (NUEVA)
# ---------------------------------------------------------------------------

def find_and_diagnose_agents(available_agents, target_names: list) -> dict:
    """
    Busca agentes específicos y reporta diagnósticos detallados.
    Útil para agentes como Promeia, Yuzuha y Nangong Yu.
    """
    agents_list = list(available_agents)
    
    logger.info("\n" + "="*80)
    logger.info("DIAGNÓSTICO DETALLADO DE AGENTES ESPECÍFICOS")
    logger.info("="*80 + "\n")
    
    results = {}
    
    for target_name in target_names:
        logger.info(f"\nBuscando agente: '{target_name}'")
        logger.info("-" * 80)
        
        found_agents = [a for a in agents_list if _agent_name(a).lower() == target_name.lower()]
        
        if not found_agents:
            logger.warning(f"⚠️ No se encontró agente con nombre '{target_name}'")
            results[target_name] = {"found": False, "data": None}
            continue
        
        agent = found_agents[0]  # Primer match
        
        logger.info(f"✓ Agente encontrado")
        logger.info(f"  ID: {getattr(agent, 'id', '?')}")
        logger.info(f"  Nombre: {_agent_name(agent)}")
        logger.info(f"  Rango: {getattr(agent, 'rank', '?')}")
        logger.info(f"  Specialty: {_specialty_name(agent)}")
        logger.info(f"  Faction ID: {_faction_id(agent)}")
        logger.info(f"  Attribute ID: {_attribute_id(agent)}")
        
        reqs = getattr(agent, "additional_ability_requirements", None)
        logger.info(f"  Additional Ability Requirements: {reqs if reqs else '❌ NO DEFINIDO (usará fallback)'}")
        
        # Validación profunda
        validation = _validate_agent_data(agent)
        
        results[target_name] = {
            "found": True,
            "data": {
                "name": _agent_name(agent),
                "id": getattr(agent, 'id', '?'),
                "rank": getattr(agent, 'rank', '?'),
                "specialty": _specialty_name(agent),
                "faction_id": _faction_id(agent),
                "attribute_id": _attribute_id(agent),
                "requirements": reqs,
                "validation": validation,
            }
        }
    
    logger.info("\n" + "="*80)
    logger.info("FIN DEL DIAGNÓSTICO")
    logger.info("="*80 + "\n")
    
    return results


# ---------------------------------------------------------------------------
# Función auxiliar para crear equipos de prueba (NUEVA)
# ---------------------------------------------------------------------------

def test_team_combination(available_agents, agent_names: list) -> dict:
    """
    Crea un equipo con los agentes especificados y lo evalúa.
    Útil para probar combinaciones específicas.
    """
    agents_list = list(available_agents)
    
    if len(agent_names) != 3:
        logger.error(f"❌ Se requieren exactamente 3 nombres de agentes")
        return None
    
    selected_agents = []
    for name in agent_names:
        found = [a for a in agents_list if _agent_name(a).lower() == name.lower()]
        if not found:
            logger.error(f"❌ No se encontró agente: '{name}'")
            return None
        selected_agents.append(found[0])
    
    logger.info("\n" + "="*80)
    logger.info(f"PRUEBA DE EQUIPO PERSONALIZADO")
    logger.info("="*80 + "\n")
    logger.info(f"Agentes seleccionados: {' + '.join(agent_names)}\n")
    
    return evaluate_team(selected_agents)


# ---------------------------------------------------------------------------
# Función de reporte de depuración (NUEVA)
# ---------------------------------------------------------------------------

def generate_debug_report(available_agents) -> str:
    """
    Genera un reporte completo de depuración de todos los agentes.
    """
    agents_list = list(available_agents)
    
    report = []
    report.append("="*80)
    report.append("REPORTE DE DEPURACIÓN - INVENTARIO DE AGENTES")
    report.append("="*80)
    report.append(f"Total de agentes: {len(agents_list)}\n")
    
    report.append("AGENTES CON DATOS INCOMPLETOS:")
    report.append("-"*80)
    
    incomplete_count = 0
    
    for idx, agent in enumerate(agents_list):
        issues = []
        
        if not _specialty_name(agent):
            issues.append("sin specialty")
        
        if _faction_id(agent) is None:
            issues.append("sin faction_id")
        
        if _attribute_id(agent) is None:
            issues.append("sin attribute_id")
        
        if not getattr(agent, "additional_ability_requirements", None):
            issues.append("sin additional_ability_requirements")
        
        if issues:
            incomplete_count += 1
            report.append(f"{idx+1}. {_agent_name(agent)}")
            report.append(f"   Problemas: {', '.join(issues)}")
    
    if incomplete_count == 0:
        report.append("✓ Todos los agentes tienen datos completos")
    else:
        report.append(f"\n⚠️ Total de agentes incompletos: {incomplete_count}/{len(agents_list)}")
    
    report.append("\n" + "="*80)
    report.append("LISTADO COMPLETO DE AGENTES:")
    report.append("="*80)
    
    for idx, agent in enumerate(agents_list, 1):
        report.append(f"\n#{idx} - {_agent_name(agent)}")
        report.append(f"  ID: {getattr(agent, 'id', '?')}")
        report.append(f"  Rango: {getattr(agent, 'rank', '?')}")
        report.append(f"  Specialty: {_specialty_name(agent)}")
        report.append(f"  Faction ID: {_faction_id(agent)}")
        report.append(f"  Attribute ID: {_attribute_id(agent)}")
        reqs = getattr(agent, "additional_ability_requirements", None)
        report.append(f"  Requirements: {reqs if reqs else 'NO DEFINIDO'}")
    
    report.append("\n" + "="*80)
    
    return "\n".join(report)
