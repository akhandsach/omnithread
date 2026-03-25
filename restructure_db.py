import json
from urllib.parse import urlparse

print("Initializing Formal Taxonomy Protocol...")

with open("data.js", "r", encoding="utf-8") as f:
    content = f.read()

json_str = content.split("resources: ")[1].rsplit("}", 1)[0].strip()
resources = json.loads(json_str)

def parse_category(title, desc, old_cat, old_subcat, url):
    text = f"{title} {desc} {old_cat} {old_subcat} {url}".lower()
    
    # 1. AI & Machine Learning
    if any(k in text for k in [' ai ', 'gpt', 'llm', 'machine learning', 'artificial intelligence', 'openrouter', 'futurepedia', 'futuretools', 'model', 'neural', 'generative']):
        return "AI & Machine Learning", "AI Application" if 'app' in text else "AI Tool"
        
    # 2. Design & UI/UX
    if any(k in text for k in ['design', 'ui/ux', 'color', 'palette', 'landing page', 'awwwards', 'font', 'graphic', 'figma', 'land-book']):
        return "Design & UI/UX", "Design Resource"
        
    # 3. Development & IT
    if any(k in text for k in ['dev', 'code', 'api', 'framework', 'library', 'github', 'open source lib', 'programming', 'css', 'html', 'react', 'host', 'server', 'libhunt']):
        return "Development & IT", "Developer Tool"
        
    # 4. Entertainment & Gaming
    if any(k in text for k in ['game', 'itch.io', 'play', 'indie', 'music', 'audio', 'entertainment']):
        return "Entertainment & Gaming", "Interactive Media"
        
    # 5. Software & Utilities
    if any(k in text for k in ['software', 'utility', 'app', 'portable', 'freeware', 'alternative', 'windows', 'mac', 'linux', 'tool']):
        return "Software & Utilities", "OS Application"

    # 6. Business & Productivity
    if any(k in text for k in ['startup', 'producthunt', 'business', 'office', 'manage', 'task', 'note', 'calendar', 'email']):
        return "Business & Productivity", "Productivity Tech"
        
    # 7. Web & Internet
    if any(k in text for k in ['reddit', 'curiosity', 'beautiful', 'weird', 'internet']):
        return "Web & Internet", "Curiosity"

    return "Web & Internet", "Web Resource"

# Exact-match deduplication buffers
seen_titles = set()
seen_urls = set()

formal_resources = []
for r in resources:
    url = r['url']
    title = r['title'].strip()
    
    # Strong deduplication constraint ensuring true uniqueness
    if title.lower() in seen_titles or url in seen_urls:
        continue
    
    seen_titles.add(title.lower())
    seen_urls.add(url)
    
    old_cat = r.get('category', '')
    old_subcat = r.get('subcategory', '')
    desc = r.get('description', '')
    
    macro_cat, new_sub = parse_category(title, desc, old_cat, old_subcat, url)
    
    # Clean up repetitive scraper noise
    desc = desc.replace("High-fidelity indie video game title hosted on the Itch.io distribution platform.", "A highly-rated verified indie game.")
    desc = desc.replace("A powerful open-source or freeware Windows application strictly packaged for portable use across drives without persistent installation.", "Standalone portable freeware application.")
    desc = desc.replace("Highly rated utility extracted automatically from", "Trending platform resource via")
    desc = desc.replace("Aggregated resource directly sourced from", "Trending platform resource via")
    
    icon_map = {
        "Development & IT": "fa-code",
        "AI & Machine Learning": "fa-brain",
        "Design & UI/UX": "fa-palette",
        "Entertainment & Gaming": "fa-gamepad",
        "Software & Utilities": "fa-laptop-code",
        "Business & Productivity": "fa-briefcase",
        "Web & Internet": "fa-globe"
    }

    r['category'] = macro_cat
    r['subcategory'] = new_sub
    r['description'] = desc
    r['icon'] = icon_map[macro_cat]
    
    formal_resources.append(r)

output = f"// Auto-scraped OmniThread Database\nconst omnithreadData = {{\n    resources: {json.dumps(formal_resources, indent=4)}\n}};"
with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)

print(f"Taxonomy Integration Complete! Restructured {len(formal_resources)} pristine resources perfectly enclosed into 7 Macro Categories.")
