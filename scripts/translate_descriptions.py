import json

# Diccionario de traducciones
translations = {
    # Facciones
    "Belobog Heavy Industries": "Belobog Heavy Industries",  # Mantener nombre propio
    "Cunning Hares": "Cunning Hares",  # Mantener nombre propio
    "Victoria Housekeeping Co.": "Victoria Housekeeping Co.",  # Mantener nombre propio
    "Sons of Calydon": "Sons of Calydon",  # Mantener nombre propio
    "Hollow Corporation": "Hollow Corporation",  # Mantener nombre propio
    "Public Security Bureau": "Public Security Bureau",  # Mantener nombre propio
    "Obol Squad": "Obol Squad",  # Mantener nombre propio
    "Nightsquad": "Nightsquad",  # Mantener nombre propio
    "Yunkui Summit": "Yunkui Summit",  # Mantener nombre propio
    "Krampus": "Krampus",  # Mantener nombre propio
    
    # Atributos y términos
    "Faction": "facción",
    "Attribute": "atributo",
    "Physical": "Físico",
    "Fire": "Fuego",
    "Ice": "Hielo",
    "Electric": "Eléctrico",
    "Ether": "Éter",
    "Auric Ink": "Tinta Áurica",
    
    # Specialties
    "Attack": "Ataque",
    "Stun": "Aturdimiento",
    "Anomaly": "Anomalía",
    "Support": "Apoyo",
    "Rupture": "Ruptura",
    "Defense": "Defensa",
    
    # Términos de juego
    "Chain Attack": "Ataque en Cadena",
    "Ultimate": "Ultimate",
    "CRIT Rate": "Tasa Crítica",
    "CRIT DMG": "Daño Crítico",
    "DMG": "daño",
    "RES": "RES",
    "DEF": "DEF",
    "HP": "HP",
    "ATK": "ATK",
    "PEN Ratio": "PEN Ratio",
    "Daze": "Aturdimiento",
    "Shock": "Shock",
    "Freeze": "Congelación",
    "Burn": "Quemadura",
    "Venom": "Veneno",
    "Corruption": "Corrupción",
    "Disorder": "Desorden",
    "Aftershock": "Réplicas",
    "Sheer Force": "Fuerza Pura",
    "Sheer DMG": "daño Puro",
    "Decibels": "decibelios",
    "Energy": "Energía",
    "Burst Mode": "Modo Ráfaga",
    "off-field": "fuera de campo",
    "stacks": "stacks",
    "specialty": "especialidad",
    "specialized": "especializado",
    "specialized en": "especializado en",
}

def translate_text(text):
    result = text
    # Ordenar por longitud de mayor a menor para evitar reemplazos parciales
    for eng, esp in sorted(translations.items(), key=lambda x: len(x[0]), reverse=True):
        result = result.replace(eng, esp)
    return result

# Leer el archivo
with open('teambuilder/fixtures/agents_seed.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Traducir cada agente
for agent in data:
    if 'fields' in agent and 'ability_description' in agent['fields']:
        desc = agent['fields']['ability_description']
        translated = translate_text(desc)
        agent['fields']['ability_description'] = translated

# Guardar el archivo
with open('teambuilder/fixtures/agents_seed.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("Traducción completada!")