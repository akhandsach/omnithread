import urllib.request
import re
import json

with open("data.js", "r", encoding="utf-8") as f:
    content = f.read()

json_str = content.split("resources: ")[1].rsplit("}", 1)[0].strip()
resources = json.loads(json_str)

url = "https://raw.githubusercontent.com/ripienaar/free-for-dev/master/README.md"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
html = urllib.request.urlopen(req).read().decode('utf-8')

pattern = re.compile(r'\[([^\]]+)\]\((https?://[^)]+)\)(.*)')
matches = pattern.findall(html)

added = 0
for title, link, desc in matches:
    if "github.com/ripienaar" in link or "build status" in title.lower(): continue
    desc = re.sub(r'<[^>]+>', '', desc).strip()
    if desc.startswith('- ') or desc.startswith(': ') or desc.startswith(' -'): desc = desc[2:].strip()
    
    resources.append({
        "title": title.strip(),
        "url": link.strip(),
        "category": "Developer Tools",
        "description": desc.strip() if desc else "A powerful free tool for developers and IT engineers.",
        "icon": "fa-code"
    })
    added += 1

seen = set()
unique = []
for r in resources:
    if r['url'] not in seen:
        seen.add(r['url'])
        unique.append(r)

output = f"// Auto-scraped The Infinite Index Database\nconst megathreadData = {{\n    resources: {json.dumps(unique, indent=4)}\n}};"
with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)

print(f"Added {added} links. Total unique links: {len(unique)}")
