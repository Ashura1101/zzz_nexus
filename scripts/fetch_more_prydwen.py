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
        idx = data.lower().find('core passive')
    if idx == -1:
        return "NOT FOUND"
    snippet = data[idx:idx+2000]
    clean = re.sub(r'<script[^>]*>.*?</script>', '', snippet, flags=re.DOTALL)
    clean = re.sub(r'<style[^>]*>.*?</style>', '', clean, flags=re.DOTALL)
    clean = re.sub(r'<[^>]+>', '\n', clean)
    lines = [l.strip() for l in clean.split('\n') if l.strip()]
    return '\n'.join(lines[:20])

more_agents = [
    ("Sunna", "https://prydwen.gg/zenless/characters/sunna"),
    ("Aria", "https://prydwen.gg/zenless/characters/aria"),
    ("Nangong Yu", "https://prydwen.gg/zenless/characters/nangong-yu"),
    ("Cissia", "https://prydwen.gg/zenless/characters/cissia"),
    ("Promeia", "https://prydwen.gg/zenless/characters/promeia"),
    ("Astra Yao", "https://prydwen.gg/zenless/characters/astra"),
    ("Piper Wheel", "https://prydwen.gg/zenless/characters/piper"),
    ("Lucy", "https://prydwen.gg/zenless/characters/lucy"),
    ("Soukaku", "https://prydwen.gg/zenless/characters/soukaku"),
    ("Zhao", "https://prydwen.gg/zenless/characters/zhao"),
    ("Ye Shunguang", "https://prydwen.gg/zenless/characters/ye-shunguang"),
    ("Ukinami Yuzuha", "https://prydwen.gg/zenless/characters/ukinami-yuzuha"),
    ("Alice Thymefield", "https://prydwen.gg/zenless/characters/alice-thymefield"),
    ("Ju Fufu", "https://prydwen.gg/zenless/characters/ju-fufu"),
    ("Dialyn", "https://prydwen.gg/zenless/characters/dialyn"),
    ("Banyue", "https://prydwen.gg/zenless/characters/banyue"),
]

output_lines = []
for name, url in more_agents:
    output_lines.append(f"=== {name} ===")
    data = fetch_url(url)
    text = extract_add_ability(data)
    output_lines.append(text)
    output_lines.append("")

with open("prydwen_more.txt", "w", encoding="utf-8") as f:
    f.write('\n'.join(output_lines))

print("Done! Saved to prydwen_more.txt")