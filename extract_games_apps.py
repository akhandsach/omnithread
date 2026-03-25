import json
import cloudscraper
import re

print("Initializing Precision Extraction Protocol...")
scraper = cloudscraper.create_scraper()

with open("data.js", "r", encoding="utf-8") as f:
    content = f.read()

json_str = content.split("resources: ")[1].rsplit("}", 1)[0].strip()
resources = json.loads(json_str)

# 1. PURGING Targeted Categories
categories_to_purge = ['generative ai hub', 'landing page layouts', 'movies & tv', 'movies']
filtered = []
for r in resources:
    cat = r.get('category', '').lower()
    if cat not in categories_to_purge:
        filtered.append(r)

resources = filtered
url_map = {r['url']: True for r in resources}
added_count = 0

def add_link(title, url, cat, subcat, desc, icon):
    global added_count
    if url not in url_map and url.startswith("http"):
        resources.append({
            "title": title.title()[:50] if title else "Resource",
            "url": url,
            "category": cat,
            "subcategory": subcat,
            "description": desc,
            "icon": icon
        })
        url_map[url] = True
        added_count += 1

# 2. Extract PortableApps
try:
    print("Siphoning the PortableApps Directory Ecosystem...")
    req = scraper.get("https://portableapps.com/apps")
    if req.status_code == 200:
        # PortableApps HTML structurally defines their primary freeware via explicit /apps/ routing
        links = re.findall(r'<a[^>]*href="(/apps/[^"]+)"[^>]*>([^<]+)</a>', req.text)
        for url_path, title in links:
            if "Portable Edition" in title or "Portable" in title:
                full_url = f"https://portableapps.com{url_path}"
                clean_title = title.replace(", Portable Edition", "").replace(" Portable", "").strip()
                add_link(clean_title, full_url, "Portable Software", "Windows Freeware OS Utilities", "A powerful open-source or freeware Windows application strictly packaged for portable use across drives without persistent installation.", "fa-usb")
        print("PortableApps extraction completed.")
except Exception as e: print("PortableApps extraction failed:", e)

# 3. Extract Itch.io Top Rated Games
try:
    print("Initiating deep fetch of Itch.io Indie Games Matrix...")
    # Polling Top-Rated charts directly from the HTML architecture
    for page in range(1, 15):
        req = scraper.get(f"https://itch.io/games/top-rated?page={page}")
        if req.status_code == 200:
            games = re.findall(r'<a class="title game_link" data-action="game_grid" href="(https://[^"]+\.itch\.io/[^"]+)">(.*?)</a>', req.text)
            for url, title in games:
                add_link(title, url, "Indie Games", "Itch.io Curated Rating", f"High-fidelity indie video game title hosted on the Itch.io distribution platform.", "fa-gamepad")
            print(f"Itch.io grid {page} fundamentally parsed.")
        else: break
except Exception as e: print("Itch.io extraction failed:", e)

print("Writing pristine state definitions safely back to JSON core architecture...")
output = f"// Auto-scraped OmniThread Database\nconst omnithreadData = {{\n    resources: {json.dumps(resources, indent=4)}\n}};"
with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)

print(f"Mission Complete! Database final scale has been radically shifted: {len(resources)}")
