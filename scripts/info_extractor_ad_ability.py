"""
Extractor de "Additional Ability" de todos los agentes de ZZZ en Prydwen.gg
- Usa la lista exacta de slugs requerida para las URLs de la web.
- Cruza la información con el JSON original protegiendo PKs, atributos y requisitos originales.
- MOTOR DE LIMPIEZA MEJORADO: Evita caracteres de puntuación huérfanos y números basura.

Requiere: pip install playwright beautifulsoup4
Luego: playwright install chromium
"""

from __future__ import annotations

import json
import time
import re
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

# ─────────────────────────────────────────────
# LISTA DE AGENTES ORDENADA CRONOLÓGICAMENTE (SLUGS EXACTOS DE LA WEB)
# ─────────────────────────────────────────────
CHARACTER_SLUGS = [
    "anby-demara", "billy-kid", "nicole-demara", "nekomata",
    "anton", "ben", "grace-howard", "koleda",
    "corin", "rina", "ellen", "soukaku", "soldier-11", "lucy", "piper",
    "zhu-yuan", "qingyi", "seth", "jane-doe", "caesar", "burnice",
    "yanagi", "lighter", "harumasa", "miyabi", "astra-yao", "evelyn",
    "pulchra", "anby-demara-soldier-0", "trigger", "vivian", "hugo",
    "pan-yinhu", "yixuan", "ju-fufu", "ukinami-yuzuha", "alice", "seed",
    "orphie-and-magus", "lucia", "manato", "yidhari", "dialyn", "banyue",
    "ye-shunguang", "zhao", "sunna", "aria", "nangong-yu", "cissia",
    "promeia", "billy-starlight",
]

# ─────────────────────────────────────────────
# MAPEO: SLUG WEB -> NOMBRE EXACTO EN TU BASE DE DATOS
# ─────────────────────────────────────────────
MAPPING_SLUG_TO_JSON_NAME = {
    "anby-demara": "Anby Demara", "billy-kid": "Billy Kid", "nicole-demara": "Nicole Demara", "nekomata": "Nekomata",
    "anton": "Anton Ivanov", "ben": "Ben Bigger", "grace-howard": "Grace Howard", "koleda": "Koleda Belobog",
    "corin": "Corin Wickes", "rina": "Rina", "ellen": "Ellen Joe", "soukaku": "Soukaku", "soldier-11": "Soldier 11",
    "lucy": "Lucy", "piper": "Piper Wheel", "zhu-yuan": "Zhu Yuan", "qingyi": "Qingyi", "seth": "Seth Lowell",
    "jane-doe": "Jane Doe", "caesar": "Caesar King", "burnice": "Burnice White", "yanagi": "Yanagi", "lighter": "Lighter",
    "harumasa": "Harumasa", "miyabi": "Miyabi", "astra-yao": "Astra Yao", "evelyn": "Evelyn Chevalier",
    "pulchra": "Pulchra Fellini", "anby-demara-soldier-0": "Soldier 0 - Anby", "trigger": "Trigger",
    "vivian": "Vivian", "hugo": "Hugo", "pan-yinhu": "Pan Yinhu", "yixuan": "Yixuan", "ju-fufu": "Ju Fufu",
    "ukinami-yuzuha": "Ukinami Yuzuha", "alice": "Alice Thymefield", "seed": "Seed", "orphie-and-magus": "Orphie & Magus",
    "lucia": "Lucia Elowen", "manato": "Komano Manato", "yidhari": "Yidhari Murphy", "dialyn": "Dialyn", "banyue": "Banyue",
    "ye-shunguang": "Ye Shunguang", "zhao": "Zhao", "sunna": "Sunna", "aria": "Aria", "nangong-yu": "Nangong Yu",
    "cissia": "Cissia", "promeia": "Promeia", "billy-starlight": "Starlight Billy"
}

# ─────────────────────────────────────────────
# VERDAD ABSOLUTA DE TU BASE DE DATOS (REQUISITOS EXTRAÍDOS FIELMENTE DE AGENTS_SEED_2.JSON)
# ─────────────────────────────────────────────
AGENTS_DATABASE_TRUTH = {
    "Anby Demara": {"pk": 1, "rank": "A", "faction": 1, "attribute": 2, "specialty": 2, "image": "agents/anby_demara.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Nicole Demara": {"pk": 2, "rank": "A", "faction": 1, "attribute": 5, "specialty": 4, "image": "agents/nicole_demara.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Nekomata": {"pk": 3, "rank": "S", "faction": 1, "attribute": 4, "specialty": 1, "image": "agents/nekomata.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Billy Kid": {"pk": 4, "rank": "A", "faction": 1, "attribute": 4, "specialty": 1, "image": "agents/billy_kid.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Anton Ivanov": {"pk": 5, "rank": "A", "faction": 2, "attribute": 2, "specialty": 1, "image": "agents/anton_ivanov.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Ben Bigger": {"pk": 6, "rank": "A", "faction": 2, "attribute": 1, "specialty": 5, "image": "agents/ben_bigger.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Grace Howard": {"pk": 7, "rank": "S", "faction": 2, "attribute": 2, "specialty": 3, "image": "agents/grace_howard.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Koleda Belobog": {"pk": 8, "rank": "S", "faction": 2, "attribute": 1, "specialty": 2, "image": "agents/koleda_belobog.jpg", "requirements": ["same_faction", "same_attribute", "specialty:Rupture"]},
    "Ellen Joe": {"pk": 9, "rank": "S", "faction": 3, "attribute": 3, "specialty": 1, "image": "agents/ellen_joe.jpg", "requirements": ["same_faction", "same_attribute", "specialty:Stun"]},
    "Von Lycaon": {"pk": 10, "rank": "S", "faction": 3, "attribute": 3, "specialty": 2, "image": "agents/von_lycaon.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Corin Wickes": {"pk": 11, "rank": "A", "faction": 3, "attribute": 4, "specialty": 1, "image": "agents/corin_wickes.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Rina": {"pk": 12, "rank": "S", "faction": 3, "attribute": 2, "specialty": 4, "image": "agents/rina.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Zhu Yuan": {"pk": 13, "rank": "S", "faction": 5, "attribute": 5, "specialty": 1, "image": "agents/zhu_yuan.jpg", "requirements": ["same_faction", "specialty:Support"]},
    "Qingyi": {"pk": 14, "rank": "S", "faction": 5, "attribute": 2, "specialty": 2, "image": "agents/qingyi.jpg", "requirements": ["same_faction", "specialty:Attack"]},
    "Seth Lowell": {"pk": 15, "rank": "A", "faction": 5, "attribute": 2, "specialty": 5, "image": "agents/seth_lowell.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Jane Doe": {"pk": 16, "rank": "S", "faction": 5, "attribute": 4, "specialty": 3, "image": "agents/jane_doe.jpg", "requirements": ["same_faction", "specialty:Anomaly"]},
    "Soldier 11": {"pk": 27, "rank": "S", "faction": 7, "attribute": 1, "specialty": 1, "image": "agents/soldier_11.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Piper Wheel": {"pk": 18, "rank": "A", "faction": 4, "attribute": 4, "specialty": 3, "image": "agents/piper_wheel.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Lucy": {"pk": 19, "rank": "A", "faction": 4, "attribute": 1, "specialty": 4, "image": "agents/lucy.jpg", "requirements": ["same_faction", "same_attribute", "specialty:Rupture"]},
    "Burnice White": {"pk": 20, "rank": "S", "faction": 4, "attribute": 1, "specialty": 3, "image": "agents/burnice_white.jpg", "requirements": ["same_faction", "specialty:Anomaly"]},
    "Caesar King": {"pk": 21, "rank": "S", "faction": 4, "attribute": 4, "specialty": 5, "image": "agents/caesar_king.jpg", "requirements": ["same_faction"]},
    "Yanagi": {"pk": 22, "rank": "S", "faction": 6, "attribute": 2, "specialty": 3, "image": "agents/yanagi.jpg", "requirements": ["same_attribute", "specialty:Anomaly"]},
    "Lighter": {"pk": 23, "rank": "S", "faction": 4, "attribute": 1, "specialty": 2, "image": "agents/lighter.jpg", "requirements": ["same_faction", "specialty:Attack"]},
    "Pulchra Fellini": {"pk": 24, "rank": "A", "faction": 4, "attribute": 4, "specialty": 2, "image": "agents/pulchra_fellini.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Miyabi": {"pk": 25, "rank": "S", "faction": 6, "attribute": 3, "specialty": 3, "image": "agents/miyabi.jpg", "requirements": ["same_faction", "specialty:Support"]},
    "Soukaku": {"pk": 26, "rank": "A", "faction": 6, "attribute": 3, "specialty": 4, "image": "agents/soukaku.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Astra Yao": {"pk": 27, "rank": "S", "faction": 8, "attribute": 5, "specialty": 4, "image": "agents/astra_yao.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Evelyn Chevalier": {"pk": 28, "rank": "S", "faction": 8, "attribute": 1, "specialty": 1, "image": "agents/evelyn_chevalier.jpg", "requirements": ["specialty:Stun", "specialty:Support"]},
    "Trigger": {"pk": 29, "rank": "S", "faction": 7, "attribute": 2, "specialty": 2, "image": "agents/trigger.jpg", "requirements": ["same_attribute", "specialty:Attack"]},
    "Soldier 0 - Anby": {"pk": 30, "rank": "S", "faction": 12, "attribute": 2, "specialty": 1, "image": "agents/soldier_0__anby.jpg", "requirements": ["specialty:Stun", "specialty:Support"]},
    "Harumasa": {"pk": 31, "rank": "S", "faction": 6, "attribute": 2, "specialty": 1, "image": "agents/harumasa.jpg", "requirements": ["specialty:Stun", "specialty:Anomaly"]},
    "Vivian": {"pk": 32, "rank": "S", "faction": 10, "attribute": 5, "specialty": 5, "image": "agents/vivian.jpg", "requirements": ["specialty:Anomaly", "same_attribute"]},
    "Hugo": {"pk": 33, "rank": "S", "faction": 10, "attribute": 3, "specialty": 1, "image": "agents/hugo.jpg", "requirements": ["specialty:Stun", "same_attribute"]},
    "Yixuan": {"pk": 34, "rank": "S", "faction": 9, "attribute": 6, "specialty": 6, "image": "agents/yixuan.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Ju Fufu": {"pk": 35, "rank": "S", "faction": 9, "attribute": 1, "specialty": 2, "image": "agents/ju_fufu.jpg", "requirements": ["specialty:Attack", "specialty:Rupture"]},
    "Pan Yinhu": {"pk": 36, "rank": "A", "faction": 9, "attribute": 4, "specialty": 5, "image": "agents/pan_yinhu.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Ukinami Yuzuha": {"pk": 37, "rank": "S", "faction": 11, "attribute": 4, "specialty": 4, "image": "agents/ukinami_yuzuha.jpg", "requirements": ["specialty:Anomaly", "same_faction"]},
    "Alice Thymefield": {"pk": 38, "rank": "S", "faction": 11, "attribute": 4, "specialty": 3, "image": "agents/alice_thymefield.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Seed": {"pk": 39, "rank": "S", "faction": 7, "attribute": 2, "specialty": 1, "image": "agents/seed.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Orphie & Magus": {"pk": 40, "rank": "S", "faction": 7, "attribute": 1, "specialty": 1, "image": "agents/orphie_magus.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Komano Manato": {"pk": 41, "rank": "A", "faction": 11, "attribute": 1, "specialty": 6, "image": "agents/komano_manato.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Lucia Elowen": {"pk": 42, "rank": "S", "faction": 11, "attribute": 5, "specialty": 4, "image": "agents/lucia_elowen.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Yidhari Murphy": {"pk": 43, "rank": "S", "faction": 11, "attribute": 3, "specialty": 6, "image": "agents/yidhari_murphy.jpg", "requirements": ["same_faction", "same_attribute"]},
    "Dialyn": {"pk": 44, "rank": "S", "faction": 13, "attribute": 4, "specialty": 2, "image": "agents/dialyn.jpg", "requirements": ["same_faction", "specialty:Attack", "specialty:Rupture"]},
    "Banyue": {"pk": 45, "rank": "S", "faction": 13, "attribute": 1, "specialty": 6, "image": "agents/banyue.jpg", "requirements": ["specialty:Stun", "specialty:Support"]},
    "Zhao": {"pk": 46, "rank": "S", "faction": 13, "attribute": 3, "specialty": 5, "image": "agents/zhao.jpg", "requirements": ["specialty:Attack", "specialty:Anomaly", "specialty:Support"]},
    "Ye Shunguang": {"pk": 47, "rank": "S", "faction": 9, "attribute": 7, "specialty": 1, "image": "agents/ye_shunguang.jpg", "requirements": ["specialty:Support", "specialty:Defense"]},
    "Sunna": {"pk": 48, "rank": "S", "faction": 14, "attribute": 4, "specialty": 4, "image": "agents/sunna.jpg", "requirements": ["same_faction", "specialty:Attack"]},
    "Aria": {"pk": 49, "rank": "S", "faction": 14, "attribute": 5, "specialty": 3, "image": "agents/aria.jpg", "requirements": ["same_faction", "specialty:Stun", "specialty:Support"]},
    "Nangong Yu": {"pk": 50, "rank": "S", "faction": 14, "attribute": 5, "specialty": 2, "image": "agents/nangong_yu.jpg", "requirements": ["specialty:Anomaly", "same_faction"]},
    "Cissia": {"pk": 51, "rank": "S", "faction": 15, "attribute": 2, "specialty": 1, "image": "agents/cissia.jpg", "requirements": ["same_attribute", "specialty:Stun"]},
    "Promeia": {"pk": 52, "rank": "S", "faction": 13, "attribute": 3, "specialty": 3, "image": "agents/promeia.jpg", "requirements": ["specialty:Anomaly", "specialty:Support"]},
    "Starlight Billy": {"pk": 53, "rank": "S", "faction": 1, "attribute": 4, "specialty": 6, "image": "agents/starlight__billy_kid.jpg ", "requirements": ["same_faction", "same_attribute"]}
}

BASE_URL = "https://www.prydwen.gg/zenless/characters/"

_DESC_STARTERS = [
    "When", "If", "After", "Upon", "Increases", "Grants", "At", "Passive",
    "While", "The", "For", "Each", "During", "Reduce", "Reduces", "Deal",
    "Deals", "Dealing", "Whenever", "As", "Once", "On", "All", "This",
    "Gains", "Gain", "Applies", "Apply", "Triggers", "Trigger", "Generates",
    "Generate", "Provides", "Provide", "Decreases", "Decrease", "Causes",
    "Cause", "Boosts", "Boost", "Whoever", "Every", "Within", "Before",
    "Activating", "Activates", "Using", "Use", "Adds", "Add", "Resets",
    "Restores", "Restore", "Removes", "Remove", "Ignores", "Ignore",
]
_STARTER_PATTERN = r"\b(?:" + "|".join(_DESC_STARTERS) + r")\b"


def clean_final_text(text: str) -> str:
    """Aplica filtros estrictos para purificar el texto extraído sin destruir datos numéricos útiles."""
    # 1. Quita espacios múltiples, tabulaciones y saltos de línea raros
    text = re.sub(r'\s+', ' ', text).strip()
    
    # 2. Arregla signos de puntuación flotantes (ej: "word , text" -> "word, text")
    text = re.sub(r'\s+([,.:;?!])', r'\1', text)
    
    # 3. Eliminar números basura huérfanos que quedan al final DESPUÉS de un punto (ej: "2 times. 1" -> "2 times.")
    # Este regex busca un punto seguido de un espacio y un número final aislado, y conserva el punto.
    text = re.sub(r'\.\s+\b\d+\b\s*$', '.', text).strip()
    
    # 4. Asegura el cierre correcto con punto final si no lo tiene
    if text and not text.endswith('.'):
        text += '.'
            
    return text


def _split_name_and_description(raw_text: str) -> tuple[str, str]:
    raw_text = raw_text.strip()
    if not raw_text:
        return "N/A", ""

    matches = list(re.finditer(_STARTER_PATTERN, raw_text))
    for m in matches:
        prefix = raw_text[: m.start()].strip()
        word_count = len(prefix.split())
        if 1 <= word_count <= 6:
            return prefix, raw_text[m.start():].strip()

    words = raw_text.split()
    name = " ".join(words[:3]) if len(words) >= 3 else raw_text
    description = " ".join(words[3:]) if len(words) > 3 else ""
    return name, description


def extract_ability_only(html: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    text_content = soup.get_text(separator=" \n ")
    
    ability_name = "N/A"
    ability_description = ""
    lines = [l.strip() for l in text_content.split("\n") if l.strip()]

    for i, line in enumerate(lines):
        if re.search(r"\bAdditional Ability\b", line, re.IGNORECASE):
            same_line_rest = re.sub(r".*?\bAdditional Ability\b", "", line, flags=re.IGNORECASE).strip()
            collected = [same_line_rest] if same_line_rest else []
            
            for j in range(i + 1, min(i + 25, len(lines))):
                next_line = lines[j]
                
                # 🛑 DETECTOR DE CORTE: Solo nos detenemos si alcanzamos otra sección mayor de Prydwen
                if any(next_line.startswith(kw) for kw in ["Core Passive", "Skills", "Mindscape", "Build and teams"]):
                    break
                
                # ELIMINAMOS EL RE.MATCH AGRESIVO QUE BORRABA EL "2"
                # Ahora guardamos TODO, incluso si la línea es un número suelto, para reconstruir la frase.
                collected.append(next_line)

            combined = " ".join(collected).strip()
            if combined:
                ability_name, ability_description = _split_name_and_description(combined)
                # La limpieza se encarga de unificar los espacios rotos y dejar el "2" en su lugar
                ability_description = clean_final_text(ability_description)
                break

    return ability_name, ability_description


def scrape_all_characters(
    output_json="additional_abilities.json",
    output_txt="additional_abilities.txt",
):
    json_results = []

    with open(output_txt, "w", encoding="utf-8") as f:
        f.write("ADDITIONAL ABILITY (ENGLISH) — ZZZ Agents\n")
        f.write("Fuente: https://www.prydwen.gg/zenless/characters\n")
        f.write("=" * 70 + "\n\n")

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump([], f)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        total = len(CHARACTER_SLUGS)

        for idx, slug in enumerate(CHARACTER_SLUGS, 1):
            url = BASE_URL + slug
            
            real_name = MAPPING_SLUG_TO_JSON_NAME.get(slug)
            if not real_name or real_name not in AGENTS_DATABASE_TRUTH:
                continue
            
            local_data = AGENTS_DATABASE_TRUTH[real_name]
            print(f"[{idx}/{total}] Procesando {real_name}...")

            try:
                page.goto(url, wait_until="domcontentloaded", timeout=45000)
                try:
                    page.wait_for_selector("text=Additional Ability", timeout=8000)
                except:
                    pass

                html = page.content()
                ability_name, ability_description = extract_ability_only(html)

                if not ability_description:
                    page.wait_for_timeout(2500)
                    html = page.content()
                    ability_name, ability_description = extract_ability_only(html)

            except Exception as e:
                print(f"  ✗ Error al cargar {slug}: {e}")
                continue

            if not ability_description or ability_name in ["N/A", "ERROR"]:
                print(f"  ⏩ IGNORADO: No se encontró texto de habilidad válido.")
                continue

            json_fixture = {
                "model": "teambuilder.agent",
                "pk": local_data["pk"],
                "fields": {
                    "name": real_name,
                    "rank": local_data["rank"],
                    "faction": local_data["faction"],
                    "attribute": local_data["attribute"],
                    "specialty": local_data["specialty"],
                    "image": local_data["image"],
                    "image_url": "",
                    "additional_ability_requirements": local_data["requirements"],
                    "ability_description": ability_description
                }
            }
            
            if local_data["pk"] == 1:
                json_fixture = {"comment": "=== VERSION 1.0 — AGENTES LANZAMIENTO ===", **json_fixture}

            json_results.append(json_fixture)

            with open(output_txt, "a", encoding="utf-8") as f:
                f.write(f"SLUG WEB: {slug} -> BASE DATOS: {real_name.upper()}\n")
                f.write("-" * 50 + "\n")
                f.write(f"Habilidad: {ability_name}\n")
                f.write(f"Descripción Limpia (EN): {ability_description}\n")
                f.write("\n" + "=" * 70 + "\n\n")

            with open(output_json, "w", encoding="utf-8") as f:
                json.dump(json_results, f, ensure_ascii=False, indent=2)

            time.sleep(1.0)

        browser.close()

    print(f"\n✅ ¡Listo! Descripciones extraídas y sanitizadas sin basura numérica ni puntuación rota.")
    return json_results


if __name__ == "__main__":
    scrape_all_characters()