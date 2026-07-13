# Real analysis: The JSON format uses OR logic (ANY condition met activates ability)
# "shares the same Attribute or Faction" = same_attribute OR same_faction = ["same_faction", "same_attribute"] ✅
# So many matches I flagged as mismatches are actually correct!

# REAL MISMATCHES based on Prydwen data:

mismatches = {
    # Ellen Joe: "Stun character or shares the same Attribute or Faction"
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["specialty:Stun", "same_faction", "same_attribute"]
    "Ellen Joe (pk=9)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_faction", "same_attribute", "specialty:Stun"],
        "reason": "Official: 'Stun character OR shares the same Attribute or Faction'"
    },
    
    # Burnice White: "Anomaly character or shares the same Faction"
    # Current: ["same_faction", "same_attribute"]  
    # Should be: ["specialty:Anomaly", "same_faction"]
    "Burnice White (pk=20)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_faction", "specialty:Anomaly"],
        "reason": "Official: 'Anomaly character OR shares the same Faction'"
    },
    
    # Lighter: "Attack character or shares the same Faction"
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["specialty:Attack", "same_faction"]
    "Lighter (pk=23)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_faction", "specialty:Attack"],
        "reason": "Official: 'Attack character OR shares the same Faction'"
    },
    
    # Yanagi: "Anomaly character or shares the same attribute"
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["same_attribute", "specialty:Anomaly"]
    "Yanagi (pk=22)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_attribute", "specialty:Anomaly"],
        "reason": "Official: 'Anomaly character OR shares the same attribute'"
    },
    
    # Trigger: "Attack character or shares the same attribute"
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["same_attribute", "specialty:Attack"]
    "Trigger (pk=29)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_attribute", "specialty:Attack"],
        "reason": "Official: 'Attack character OR shares the same attribute'"
    },
    
    # Jane Doe: "Anomaly Agents or Agents of the same faction"
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["same_faction", "specialty:Anomaly"]
    "Jane Doe (pk=16)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_faction", "specialty:Anomaly"],
        "reason": "Official: 'Anomaly Agents OR Agents of the same faction'"
    },
    
    # Koleda Belobog: "shares the same Attribute or Faction or is a Rupture character"
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["same_faction", "same_attribute", "specialty:Rupture"]
    "Koleda Belobog (pk=8)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_faction", "same_attribute", "specialty:Rupture"],
        "reason": "Official: 'shares the same Attribute or Faction or is a Rupture character'"
    },
    
    # Caesar King: "can activate Defensive Assist or shares the same Faction"
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["same_faction"] (Defensive Assist = Defense specialty approximation)
    "Caesar King (pk=21)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_faction"],
        "reason": "Official: 'Defensive Assist OR shares the same Faction' (removed same_attribute)"
    },
    
    # Miyabi: "Support character or shares the same faction"
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["same_faction", "specialty:Support"]
    "Miyabi (pk=25)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["same_faction", "specialty:Support"],
        "reason": "Official: 'Support character OR shares the same faction'"
    },
    
    # Evelyn: "Stun or Support character" (no faction/attribute option!)
    # Current: ["same_faction", "same_attribute"]
    # Should be: ["specialty:Stun", "specialty:Support"]
    "Evelyn Chevalier (pk=28)": {
        "current": ["same_faction", "same_attribute"],
        "expected": ["specialty:Stun", "specialty:Support"],
        "reason": "Official: 'Stun or Support character' (NO faction/attribute option)"
    },
    
    # Nekomata: "shares the same Attribute or Faction"
    # Current: ["same_faction", "same_attribute"] ✅ Already correct
    # NO CHANGE NEEDED
    
    # Soldier 11: "shares the same Attribute or Faction"  
    # Current: ["same_faction", "same_attribute"] ✅ Already correct
    # NO CHANGE NEEDED
}

print("REAL MISMATCHES TO CORRECT IN agents_seed.json")
print("=" * 80)
for name, info in sorted(mismatches.items()):
    print(f"\n{name}:")
    print(f"  Current: {info['current']}")
    print(f"  Correct: {info['expected']}")
    print(f"  Reason: {info['reason']}")