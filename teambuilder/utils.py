import itertools

def get_best_teams(available_agents, top_n=5):
    """
    Calculates the best possible teams of 3 agents based on core synergy and role balance.

    Parameters:
    available_agents (list or QuerySet of Agent): The list of Agent objects available.
        For optimal database performance when passing a QuerySet, ensure to call
        .select_related('faction', 'attribute', 'specialty') on it beforehand.
    top_n (int): The maximum number of recommended teams to return (default 5).

    Returns:
    list of dict: A list of dictionaries representing the best teams, sorted by
        total_score in descending order. Empty list [] if available_agents contains
        fewer than 3 agents.
    """
    agents_list = list(available_agents)
    if len(agents_list) < 3:
        return []

    evaluated_teams = []

    for combo in itertools.combinations(agents_list, 3):
        a1, a2, a3 = combo

        # Synergy Core evaluation:
        # A character's passive triggers if there is at least one other character
        # with the same faction OR attribute.
        synergy1 = (
            a1.faction_id == a2.faction_id or a1.faction_id == a3.faction_id or
            a1.attribute_id == a2.attribute_id or a1.attribute_id == a3.attribute_id
        )
        synergy2 = (
            a2.faction_id == a1.faction_id or a2.faction_id == a3.faction_id or
            a2.attribute_id == a1.attribute_id or a2.attribute_id == a3.attribute_id
        )
        synergy3 = (
            a3.faction_id == a1.faction_id or a3.faction_id == a2.faction_id or
            a3.attribute_id == a1.attribute_id or a3.attribute_id == a2.attribute_id
        )

        synergies_active = [synergy1, synergy2, synergy3]
        synergy_score = sum(10 for s in synergies_active if s)

        # Role Balance evaluation:
        # Active if there is at least one Attack agent and at least one Stun agent.
        specialties = [a1.specialty.name, a2.specialty.name, a3.specialty.name]
        has_attack = "Attack" in specialties
        has_stun = "Stun" in specialties
        role_balance_active = has_attack and has_stun
        role_score = 5 if role_balance_active else 0

        total_score = synergy_score + role_score

        evaluated_teams.append({
            'agents': list(combo),
            'synergies_active': synergies_active,
            'role_balance_active': role_balance_active,
            'total_score': total_score
        })

    # Sort by total_score descending
    evaluated_teams.sort(key=lambda x: x['total_score'], reverse=True)

    return evaluated_teams[:top_n]
