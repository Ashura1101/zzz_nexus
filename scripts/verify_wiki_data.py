"""
Extractor de "Additional Ability" de todos los agentes de ZZZ en Prydwen.gg
Ordena los agentes CRONOLÓGICAMENTE usando datos obtenidos automáticamente
de la wiki de Fandom (página "Partner Archive/Change History"), en vez de
un diccionario escrito a mano.

Requiere: pip install playwright beautifulsoup4 requests
Luego: playwright install chromium
"""

from __future__ import annotations

import json
import time
import re
import unicodedata
import requests
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

# ─────────────────────────────────────────────
# 1) OBTENER EL ORDEN CRONOLÓGICO DESDE LA WIKI DE FANDOM
# ─────────────────────────────────────────────
# Esta página de la wiki lista, versión por versión, qué Agentes se
# agregaron al "Partner Archive" (= fueron lanzados). Es texto plano de
# MediaWiki, así que no hace falta un navegador, basta con requests.
WIKI_CHANGE_HISTORY_URL = "https://zenless-zone-zero.fandom.com/wiki/Partner_Archive/Change_History"

# Alias manuales para los casos en que el nombre que usa la wiki no
# coincide directamente con el slug usado por Prydwen (p. ej. nombres
# completos vs. apodos, o personajes con variantes de nombre).
NAME_TO_SLUG_ALIASES = {
    "starlight - billy kid": "billy-starlight",
    "starlight billy kid": "billy-starlight",
    "billy kid": "billy-kid",
    "von lycaon": "lycaon",
    "nekomiya mana": "nekomata",
    "koleda belobog": "koleda",
    "anby demara": "anby-demara",
    "soldier 0 - anby": "anby-demara-soldier-0",
    "soldier 0": "anby-demara-soldier-0",
    "nicole demara": "nicole-demara",
    "ukinami yuzuha": "ukinami-yuzuha",
    "yuzuha": "ukinami-yuzuha",
    "yi xuan": "yixuan",
    "yixuan": "yixuan",
    "ye shunguang": "ye-shunguang",
    "grace howard": "grace-howard",
    "pan yinhu": "pan-yinhu",
    "ju fufu": "ju-fufu",
    "orphie & magus": "orphie-and-magus",
    "orphie and magus": "orphie-and-magus",
    "nangong yu": "nangong-yu",
    "jane doe": "jane-doe",
    "astra yao": "astra-yao",
    "the storyteller": "the-storyteller",
}


def _slugify(name: str) -> str:
    """Convierte un nombre de personaje al formato de slug usado por Prydwen."""
    name = name.strip().lower()
    name = re.sub(r"\(.*?\)", "", name)  # quita "(Released in 2nd half)" etc.
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    name = name.strip()

    if name in NAME_TO_SLUG_ALIASES:
        return NAME_TO_SLUG_ALIASES[name]

    name = re.sub(r"[^a-z0-9\s-]", "", name)
    name = re.sub(r"\s+", "-", name).strip("-")
    return name


def fetch_release_patch_map() -> dict:
    """
    Descarga y parsea la página de historial de cambios del Partner Archive
    en la wiki de Fandom para construir un mapeo {slug: patch_version}.
    Si falla la descarga, devuelve un diccionario vacío (el script seguirá
    funcionando, solo sin poder ordenar cronológicamente).
    """
    print("🔎 Obteniendo orden cronológico desde la wiki de Fandom...")
    release_map: dict[str, float] = {}
    unmatched_names = []

    try:
        resp = requests.get(
            WIKI_CHANGE_HISTORY_URL,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
            timeout=20,
        )
        resp.raise_for_status()
    except Exception as e:
        print(f"  ⚠ No se pudo descargar la wiki ({e}). Se continuará sin orden cronológico.")
        return release_map

    soup = BeautifulSoup(resp.text, "html.parser")
    content = soup.find("div", class_="mw-parser-output")
    if not content:
        print("  ⚠ No se encontró el contenido principal de la página de la wiki.")
        return release_map

    current_version = None

    # Recorremos los elementos en orden: encabezados "Version X.X" y las
    # listas <ul> que vienen justo después con los nombres de agentes.
    for el in content.find_all(["h2", "h3", "ul"]):
        if el.name in ("h2", "h3"):
            heading_text = el.get_text(strip=True)
            m = re.search(r"Version\s+([\d.]+)", heading_text, re.IGNORECASE)
            if m:
                current_version = float(m.group(1))
            continue

        if el.name == "ul" and current_version is not None:
            for li in el.find_all("li", recursive=False):
                raw_name = li.get_text(strip=True)
                raw_name = re.sub(r"\(.*?\)", "", raw_name).strip()
                raw_name = raw_name.split(":")[0].strip()  # por si viene "Nombre: subtítulo"
                if not raw_name or len(raw_name) > 60:
                    continue
                slug = _slugify(raw_name)
                if not slug:
                    continue
                if slug not in release_map:
                    release_map[slug] = current_version
                    unmatched_names.append((raw_name, slug, current_version))

    print(f"  ✓ {len(release_map)} agentes mapeados a su patch de lanzamiento.")
    return release_map


# ─────────────────────────────────────────────
# 2) Lista de todos los agentes (extraída de la página principal de Prydwen)
# ─────────────────────────────────────────────
CHARACTER_SLUGS = [
    "alice", "anby-demara", "anby-demara-soldier-0", "anton", "aria",
    "astra-yao", "banyue", "ben", "billy-kid", "billy-starlight",
    "burnice", "caesar", "cissia", "claret", "corin", "dialyn",
    "ellen", "evelyn", "grace-howard", "harumasa", "hugo",
    "jane-doe", "ju-fufu", "koleda", "lighter", "lucia",
    "lucy", "lycaon", "manato", "miyabi", "nangong-yu",
    "nekomata", "nicole-demara", "norma", "orphie-and-magus",
    "pan-yinhu", "phoenix", "piper", "promeia", "pulchra",
    "pyrois", "qingyi", "remielle", "rina", "roxy",
    "seed", "seth", "severian", "sigrid", "soldier-11",
    "soukaku", "sunbringer", "sunna", "the-storyteller", "trigger",
    "velina", "vivian", "yanagi", "ye-shunguang", "yidhari",
    "yixuan", "ukinami-yuzuha", "zhao", "zhu-yuan",
]

BASE_URL = "https://www.prydwen.gg/zenless/characters/"

# ─────────────────────────────────────────────
# Diccionarios de Relaciones para el JSON (PKs)
# ─────────────────────────────────────────────
MAP_ATTRIBUTES = {
    "fire": 1, "electric": 2, "ice": 3, "physical": 4, "ether": 5,
    "auric ink": 6, "honed edge": 7, "frost": 8
}

MAP_SPECIALTIES = {
    "attack": 1, "stun": 2, "anomaly": 3, "support": 4, "defense": 5, "rupture": 6
}

MAP_FACTIONS = {
    "cunning hares": 1, "belobog heavy industries": 2, "victoria housekeeping co.": 3,
    "sons of calydon": 4, "criminal investigation special response team": 5,
    "hollow special operations section 6": 6, "obol squad": 7, "stars of lyra": 8,
    "yunkui summit": 9, "mockingbird": 10, "spook shack": 11, "defense force - silver squad": 12,
    "krampus compliance authority": 13, "angels of delusion": 14, "metropolitan order division": 15
}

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


def _split_name_and_description(raw_text: str) -> tuple[str, str]:
    raw_text = raw_text.strip()
    if not raw_text:
        return "N/A", ""

    matches = list(re.finditer(_STARTER_PATTERN, raw_text))
    for m in matches:
        prefix = raw_text[: m.start()].strip()
        word_count = len(prefix.split())
        if 1 <= word_count <= 6:
            name = prefix
            description = raw_text[m.start():].strip()
            return name, description

    words = raw_text.split()
    name = " ".join(words[:3]) if len(words) >= 3 else raw_text
    description = " ".join(words[3:]) if len(words) > 3 else ""
    return name, description


def extract_agent_data(html: str, character_slug: str, release_patch_map: dict) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    display_name = character_slug.replace("-", " ").title()
    rank = "S"
    faction_id = None
    attribute_id = None
    specialty_id = None

    text_content = soup.get_text(separator=" \n ")

    if "Rank: A" in text_content or "A-Rank" in text_content:
        rank = "A"

    for attr, pk in MAP_ATTRIBUTES.items():
        if re.search(r'\b' + re.escape(attr) + r'\b', text_content, re.IGNORECASE):
            attribute_id = pk
            break

    for spec, pk in MAP_SPECIALTIES.items():
        if re.search(r'\b' + re.escape(spec) + r'\b', text_content, re.IGNORECASE):
            specialty_id = pk
            break

    for fac, pk in MAP_FACTIONS.items():
        if re.search(re.escape(fac), text_content, re.IGNORECASE):
            faction_id = pk
            break

    ability_name = "N/A"
    ability_description = ""
    lines = [l.strip() for l in text_content.split("\n") if l.strip()]

    for i, line in enumerate(lines):
        if re.search(r"\bAdditional Ability\b", line, re.IGNORECASE):
            same_line_rest = re.sub(r".*?\bAdditional Ability\b", "", line, flags=re.IGNORECASE).strip()
            collected = [same_line_rest] if same_line_rest else []
            for j in range(i + 1, min(i + 25, len(lines))):
                next_line = lines[j]
                if any(next_line.startswith(kw) for kw in ["Core Passive", "Skills", "Mindscape", "Build and teams"]):
                    break
                collected.append(next_line)

            combined = " ".join(collected).strip()
            if combined:
                ability_name, ability_description = _split_name_and_description(combined)
                break

    requirements = []
    if ability_description:
        desc_lower = ability_description.lower()
        if "faction" in desc_lower: requirements.append("same_faction")
        if "attribute" in desc_lower or "element" in desc_lower: requirements.append("same_attribute")
    if not requirements:
        requirements = ["same_faction", "same_attribute"]

    clean_slug = character_slug.replace("-", "_")

    return {
        "display_name": display_name,
        "rank": rank,
        "faction": faction_id or 1,
        "attribute": attribute_id or 1,
        "specialty": specialty_id or 1,
        "image": f"agents/{clean_slug}.jpg",
        "requirements": requirements,
        "ability_name": ability_name,
        "ability_description": ability_description.strip() if ability_description else "",
        "release_patch": release_patch_map.get(character_slug),  # None si es desconocido
    }


def scrape_all_characters(
    output_json="additional_abilities.json",
    output_txt="additional_abilities.txt",
):
    # ── Paso 1: obtener el orden cronológico real desde la wiki ──────────────
    release_patch_map = fetch_release_patch_map()

    # Orden de navegación inicial (solo para scrapear de forma prolija;
    # el orden FINAL de salida se decide después, con facción incluida).
    nav_order_slugs = sorted(
        CHARACTER_SLUGS,
        key=lambda slug: (release_patch_map.get(slug, 999.0), slug),
    )

    missing = [s for s in CHARACTER_SLUGS if s not in release_patch_map]
    if missing:
        print(f"\n⚠ Los siguientes slugs no se encontraron en la wiki (irán al final):")
        print(f"  {', '.join(missing)}\n")

    # ── Paso 2: scrapear TODO primero y guardarlo en memoria ─────────────────
    # (No escribimos PK ni archivos finales todavía: la facción de cada
    # personaje solo se conoce DESPUÉS de scrapear su página, y la
    # necesitamos para poder agruparlos correctamente.)
    raw_results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()

        total = len(nav_order_slugs)

        for idx, slug in enumerate(nav_order_slugs, 1):
            url = BASE_URL + slug
            patch_label = release_patch_map.get(slug, "?")
            print(f"[{idx}/{total}] Scrapeando: {slug} (Patch {patch_label}) ...")

            try:
                page.goto(url, wait_until="domcontentloaded", timeout=45000)
                try:
                    page.wait_for_selector("text=Additional Ability", timeout=12000)
                except Exception:
                    pass

                html = page.content()
                agent_data = extract_agent_data(html, slug, release_patch_map)

                if not agent_data["ability_description"]:
                    page.wait_for_timeout(3000)
                    html = page.content()
                    agent_data = extract_agent_data(html, slug, release_patch_map)

            except Exception as e:
                print(f"  ✗ Error crítico en {slug}: {e}")
                continue

            if not agent_data["ability_description"] or agent_data["ability_name"] in ["N/A", "ERROR"]:
                print(f"  ⏩ Ignorado ({slug}): No cuenta con información de Additional Ability.")
                continue

            agent_data["slug"] = slug
            raw_results.append(agent_data)
            print(f"  ✓ Datos obtenidos: {agent_data['display_name']} "
                  f"(Patch {patch_label}, Facción ID {agent_data['faction']})")

            time.sleep(1.5)

        browser.close()

    # ── Paso 3: ordenar TODO junto por (patch, facción, nombre) ──────────────
    # Esto agrupa a los personajes de la misma facción dentro de cada patch,
    # en vez de solo ordenarlos cronológicamente sin tener en cuenta facción.
    raw_results.sort(
        key=lambda a: (
            a["release_patch"] if a["release_patch"] is not None else 999.0,
            a["faction"],
            a["display_name"],
        )
    )

    # ── Paso 4: asignar PK definitivo y escribir los archivos finales ────────
    json_results = []

    with open(output_txt, "w", encoding="utf-8") as f:
        f.write("ADDITIONAL ABILITY — Agentes de Zenless Zone Zero\n")
        f.write("Ordenado por: patch de lanzamiento, luego por facción\n")
        f.write("Fuente kit: https://www.prydwen.gg/zenless/characters\n")
        f.write("=" * 70 + "\n\n")

    for current_pk, agent_data in enumerate(raw_results, start=1):
        patch_label = agent_data["release_patch"] if agent_data["release_patch"] is not None else "?"
        slug = agent_data["slug"]

        json_fixture = {
            "comment": "=== VERSION 1.0 — AGENTES LANZAMIENTO (orden: patch + facción) ===" if current_pk == 1 else None,
            "model": "teambuilder.agent",
            "pk": current_pk,
            "fields": {
                "name": agent_data["display_name"],
                "rank": agent_data["rank"],
                "faction": agent_data["faction"],
                "attribute": agent_data["attribute"],
                "specialty": agent_data["specialty"],
                "image": agent_data["image"],
                "image_url": "",
                "release_patch": agent_data["release_patch"],
                "additional_ability_requirements": agent_data["requirements"],
                "ability_description": agent_data["ability_description"]
            }
        }

        if json_fixture["comment"] is None:
            del json_fixture["comment"]

        json_results.append(json_fixture)

        with open(output_txt, "a", encoding="utf-8") as f:
            f.write(f"[Patch {patch_label} | Facción ID {agent_data['faction']}] {slug.upper()}\n")
            f.write("-" * (len(slug) + 25) + "\n")
            f.write(f"Nombre: {agent_data['ability_name']}\n")
            f.write(f"Descripción: {agent_data['ability_description']}\n")
            f.write("\n" + "=" * 70 + "\n\n")

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(json_results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Proceso completado. {len(json_results)} agentes guardados, "
          f"ordenados por patch y agrupados por facción.")
    return json_results


if __name__ == "__main__":
    scrape_all_characters()