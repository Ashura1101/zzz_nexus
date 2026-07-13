import urllib.request
import re
import sys

def fetch_url(url):
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
        with urllib.request.urlopen(req, timeout=15) as response:
            return response.read().decode('utf-8', errors='ignore')
    except Exception as e:
        return None

def extract_add_ability(data):
    if not data:
        return "NO DATA"
    idx = data.lower().find('additional ability')
    if idx == -1:
        return "NOT FOUND"
    snippet = data[idx:idx+2000]
    clean = re.sub(r'<script[^>]*>.*?</script>', '', snippet, flags=re.DOTALL)
    clean = re.sub(r'<style[^>]*>.*?</style>', '', clean, flags=re.DOTALL)
    clean = re.sub(r'<[^>]+>', '\n', clean)
    lines = [l.strip() for l in clean.split('\n') if l.strip()]
    return '\n'.join(lines[:20])

agents = [
    ("Zhu Yuan", "https://prydwen.gg/zenless/characters/zhu-yuan"),
    ("Qingyi", "https://prydwen.gg/zenless/characters/qingyi"),
    ("Harumasa", "https://prydwen.gg/zenless/characters/harumasa"),
    ("Anby_Demara", "https://prydwen.gg/zenless/characters/anby"),
    ("Nicole_Demara", "https://prydwen.gg/zenless/characters/nicole"),
    ("Nekomata", "https://prydwen.gg/zenless/characters/nekomata"),
    ("Billy_Kid", "https://prydwen.gg/zenless/characters/billy"),
    ("Ellen_Joe", "https://prydwen.gg/zenless/characters/ellen"),
    ("Miyabi", "https://prydwen.gg/zenless/characters/miyabi"),
    ("Astra_Yao", "https://prydwen.gg/zenless/characters/astra"),
    ("Evelyn", "https://prydwen.gg/zenless/characters/evelyn"),
    ("Soldier_11", "https://prydwen.gg/zenless/characters/soldier-11"),
    ("Burnice", "https://prydwen.gg/zenless/characters/burnice"),
    ("Caesar", "https://prydwen.gg/zenless/characters/caesar"),
    ("Lighter", "https://prydwen.gg/zenless/characters/lighter"),
    ("Yanagi", "https://prydwen.gg/zenless/characters/yanagi"),
    ("Trigger", "https://prydwen.gg/zenless/characters/trigger"),
    ("Jane_Doe", "https://prydwen.gg/zenless/characters/jane-doe"),
    ("Grace", "https://prydwen.gg/zenless/characters/grace"),
    ("Koleda", "https://prydwen.gg/zenless/characters/koleda"),
    ("Rina", "https://prydwen.gg/zenless/characters/rina"),
    ("Lycaon", "https://prydwen.gg/zenless/characters/lycaon"),
    ("Soukaku", "https://prydwen.gg/zenless/characters/soukaku"),
    ("Anton", "https://prydwen.gg/zenless/characters/anton"),
    ("Corin", "https://prydwen.gg/zenless/characters/corin"),
    ("Piper", "https://prydwen.gg/zenless/characters/piper"),
    ("Lucy", "https://prydwen.gg/zenless/characters/lucy"),
    ("Ben", "https://prydwen.gg/zenless/characters/ben"),
    ("Seth", "https://prydwen.gg/zenless/characters/seth"),
]

results = []
for name, url in agents:
    print(f"Fetching {name}...", file=sys.stderr)
    data = fetch_url(url)
    text = extract_add_ability(data)
    results.append(f"=== {name} ===\n{text}\n")
    # Save incrementally
    with open("prydwen_data.txt", "w", encoding="utf-8") as f:
        f.write('\n'.join(results))

print("Done!")