import json
import cloudscraper
import re

with open("data.js", "r", encoding="utf-8") as f:
    content = f.read()

json_str = content.split("resources: ")[1].rsplit("}", 1)[0].strip()
resources = json.loads(json_str)

# 1. Filter out Anime and AI categories entirely
filtered = []
for r in resources:
    cat = r.get("category", "").lower()
    if 'anime' in cat or 'ai models' in cat or 'ai apps' in cat or 'ai & ml' in cat or 'ai tools' in cat:
        continue
        
    # Assign intuitive subcategories to existing payload
    subcat = "General Purpose"
    desc = r.get("description", "").lower()
    title = r.get("title", "").lower()
    
    if "api " in desc or "api" in title: subcat = "API & Integration"
    elif "host" in desc or "cloud" in desc or "server" in desc: subcat = "Cloud Architecture"
    elif "game" in desc or "play" in desc: subcat = "Interactive Gaming"
    elif "book" in desc or "read" in desc or "pdf" in desc: subcat = "Literature & Documents"
    elif "security" in desc or "crack" in desc or "auth" in desc: subcat = "Cybersecurity"
    elif "design" in desc or "color" in desc or "ui" in desc: subcat = "UI/UX Workflow"
    elif "video" in desc or "film" in desc: subcat = "Video Production"
    elif "music" in desc or "audio" in desc or "mp3" in desc: subcat = "Audio Engineering"
    elif "develop" in desc or "code" in desc or "dev" in desc: subcat = "Dev Environment"
    elif "software" in desc or "app" in desc: subcat = "Virtual Desktop Tools"
    elif "torrent" in desc or "pirat" in desc: subcat = "P2P Filesharing"
    else: subcat = "Daily Productivity"
    
    r["subcategory"] = subcat
    filtered.append(r)

resources = filtered
url_map = {r['url']: True for r in resources}

def add_new_site(title, url, cat, subcat, desc, icon="fa-globe"):
    if url not in url_map:
        resources.append({
            "title": title,
            "url": url,
            "category": cat,
            "subcategory": subcat,
            "description": desc,
            "icon": icon
        })
        url_map[url] = True

scraper = cloudscraper.create_scraper()

# 2. Add User-Specified Hubs & Scraping
hubs = [
    ("https://www.futurepedia.io/", "Futurepedia", "AI Master Directory", "Curated massive database of daily AI news and emerging tools.", "fa-microchip"),
    ("https://futuretools.io/", "FutureTools", "Emerging AI Tech", "Handpicked daily collection of cutting-edge AI software integrations.", "fa-robot"),
    ("https://openrouter.ai/", "OpenRouter", "Unified LLM APIs", "Seamless multi-model gateway API access framework.", "fa-code-branch"),
    ("https://alternativeto.net/", "AlternativeTo", "Software Crowdsourcing", "Community-vetted software and application replacements.", "fa-balance-scale"),
    ("https://www.libhunt.com/", "LibHunt", "Open Source Trending", "Daily tracker for massive open source dev libraries.", "fa-book-open"),
    ("https://www.producthunt.com/", "Product Hunt", "Startup Discovery", "The front page for new web applications and beta products.", "fa-rocket"),
    ("https://www.awwwards.com/", "Awwwards", "Premium UI/UX", "Highest quality web design inspiration awards directory.", "fa-palette"),
    ("https://land-book.com/", "Land-Book", "Landing Page Layouts", "Incredible curated landing page design templates.", "fa-object-group"),
    ("https://www.reddit.com/r/InternetIsBeautiful/", "Internet Is Beautiful", "Unique Curiosities", "Mindblowing internet projects and utilities.", "fa-reddit"),
    ("https://www.himpfen.com/awesome-lists/", "Awesome Lists", "GitHub Masterlists", "A comprehensive directory of specialized developer GitHub lists.", "fa-list")
]

for url, title, subcat, desc, icon in hubs:
    add_new_site(title, url, "Master Directories", subcat, desc, icon)

print("Scraping designated architectures...")
for url, title, subcat, desc, icon in hubs:
    try:
        res = scraper.get(url, timeout=12)
        if res.status_code == 200:
            urls = re.findall(r'href="(https://[^"]+)"', res.text)
            added_count = 0
            for u in urls:
                if added_count > 40: break
                
                # Filter out garbage
                if any(x in u for x in ["twitter.com", "github.com", "facebook", "instagram", "youtube.com", "linkedin", "apple.com", "google.com"]):
                    continue
                if url.split("//")[-1].split("/")[0] not in u and u not in url_map:
                    domain = u.split('//')[-1].split('/')[0].replace("www.", "").title()
                    add_new_site(domain, u, "Curated Extracts", f"Discovered via {title}", f"Top trending resource explicitly sourced through the {title} ecosystem.", "fa-link")
                    added_count += 1
    except Exception as e:
        print(f"Timeout on {title}.")

print("Persisting to global storage...")
output = f"// Auto-scraped OmniThread Database\nconst omnithreadData = {{\n    resources: {json.dumps(resources, indent=4)}\n}};"
with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)

print(f"Data restructuring complete. Remaining database scale with accurate subcategories: {len(resources)}")
