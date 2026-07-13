import urllib.request, re

# From agents_seed.json - current requirements
current = {
    "Anby Demara": ["same_faction", "same_attribute"],
    "Nicole Demara": ["same_faction", "same_attribute"],
    "Nekomata": ["same_faction", "same_attribute"],
    "Billy Kid": ["same_faction", "same_attribute"],
    "Anton Ivanov": ["same_faction", "same_attribute"],
    "Ben Bigger": ["same_faction", "same_attribute"],
    "Grace Howard": ["same_faction", "same_attribute"],
    "Koleda Belobog": ["same_faction", "same_attribute"],
    "Ellen Joe": ["same_faction", "same_attribute"],
    "Von Lycaon": ["same_faction", "same_attribute"],
    "Corin Wickes": ["same_faction", "same_attribute"],
    "Rina": ["same_faction", "same_attribute"],
    "Zhu Yuan": ["same_faction", "specialty:Support"],
    "Qingyi": ["same_faction", "specialty:Attack"],
    "Seth Lowell": ["same_faction", "same_attribute"],
    "Jane Doe": ["same_faction", "same_attribute"],
    "Soldier 11": ["same_faction", "same_attribute"],
    "Piper Wheel": ["same_faction", "same_attribute"],
    "Lucy": ["same_faction", "same_attribute"],
    "Burnice White": ["same_faction", "same_attribute"],
    "Caesar King": ["same_faction", "same_attribute"],
    "Lighter": ["same_faction", "same_attribute"],
    "Yanagi": ["same_faction", "same_attribute"],
    "Pulchra Fellini": ["same_faction", "same_attribute"],
    "Miyabi": ["same_faction", "same_attribute"],
    "Soukaku": ["same_faction", "same_attribute"],
    "Astra Yao": ["same_faction", "same_attribute"],
    "Evelyn Chevalier": ["same_faction", "same_attribute"],
    "Trigger": ["same_faction", "same_attribute"],
    "Harumasa": ["specialty:Stun", "specialty:Anomaly"],
}

# From Prydwen.gg - official data
prydwen_requirements = {
    "Zhu Yuan": "Support character or shares the same faction",
    "Qingyi": "Attack-type character or a character from the same faction",
    "Harumasa": "Stun or Anomaly character",
    "Nekomata": "shares the same Attribute or Faction",
    "Ellen Joe": "Stun character or shares the same Attribute or Faction",
    "Miyabi": "Support character or shares the same faction",
    "Evelyn": "Stun or Support character",
    "Soldier 11": "shares the same Attribute or Faction",
    "Burnice White": "Anomaly character or shares the same Faction",
    "Lighter": "Attack character or shares the same Faction",
    "Yanagi": "Anomaly character or shares the same attribute",
    "Trigger": "Attack character or shares the same attribute",
    "Jane Doe": "Anomaly Agents or Agents of the same faction",
    "Koleda Belobog": "shares the same Attribute or Faction or is a Rupture character",
    "Rina": "shares the same Attribute or Faction",
    "Von Lycaon": "shares the same Attribute or Faction",
    "Soukaku": "shares the same Attribute or Faction",
    "Anton Ivanov": "shares the same Attribute or Faction",
    "Corin Wickes": "shares the same Attribute or Faction",
    "Caesar King": "can activate Defensive Assist or shares the same Faction",
}

# Map Prydwen descriptions to JSON requirements format
def parse_requirement(desc):
    if not desc or desc == "NOT FOUND":
        return None
    desc = desc.lower()
    
    # Check for specialty requirements
    has_attack = "attack" in desc and "attack-type" in desc or "attack character" in desc
    has_stun = "stun character" in desc or "stun-type" in desc
    has_anomaly = "anomaly character" in desc or "anomaly agents" in desc or "anomaly-type" in desc
    has_support = "support character" in desc
    has_defensive = "defensive assist" in desc
    has_rupture = "rupture character" in desc
    has_faction = "same faction" in desc or "same faction" in desc
    has_attribute = "same attribute" in desc or "same attribute" in desc
    
    reqs = []
    
    # Specialties
    if has_attack: reqs.append("specialty:Attack")
    if has_stun: reqs.append("specialty:Stun")
    if has_anomaly: reqs.append("specialty:Anomaly")
    if has_support: reqs.append("specialty:Support")
    if has_rupture: reqs.append("specialty:Rupture")
    
    # Faction/Attribute
    if has_faction: reqs.append("same_faction")
    if has_attribute: reqs.append("same_attribute")
    
    # Defensive Assist is a special case - Caesar's requirement
    if has_defensive and not has_faction:
        # Caesar has a unique requirement we can't easily represent
        pass
    
    return reqs

print("COMPARISON: agents_seed.json vs Prydwen.gg Official Data")
print("=" * 80)
for name, current_reqs in sorted(current.items()):
    official_desc = prydwen_requirements.get(name, "NOT AVAILABLE")
    parsed = parse_requirement(official_desc) if official_desc != "NOT AVAILABLE" else None
    
    print(f"\n{name}:")
    print(f"  Current (JSON): {current_reqs}")
    print(f"  Official: {official_desc}")
    
    if parsed:
        # Sort for comparison
        current_set = set(current_reqs)
        parsed_set = set(parsed)
        
        if current_set == parsed_set and len(current_set) == len(parsed_set):
            print(f"  ✅ MATCH → {parsed}")
        else:
            print(f"  ❌ MISMATCH")
            print(f"  Expected: {parsed}")
            print(f"  Missing: {parsed_set - current_set}")
            print(f"  Extra: {current_set - parsed_set}")
    else:
        print(f"  ⚠️ No official data available")