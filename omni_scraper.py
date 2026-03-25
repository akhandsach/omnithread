import cloudscraper
import json
import time
import re

print("Initializing OmniScraper Engine...")
scraper = cloudscraper.create_scraper()

with open("data.js", "r", encoding="utf-8") as f:
    content = f.read()
json_str = content.split("resources: ")[1].rsplit("}", 1)[0].strip()
resources = json.loads(json_str)
existing_urls = {r['url'] for r in resources}
added_total = 0

def add_link(title, url, cat, desc, icon):
    global added_total
    if url not in existing_urls:
        resources.append({
            "title": title.strip(),
            "url": url.strip(),
            "category": cat,
            "description": desc.strip(),
            "icon": icon
        })
        existing_urls.add(url.strip())
        added_total += 1

# 1. Hugging Face Models (Absolute Max Scale)
try:
    print("Executing Deep Extraction: Hugging Face Models...")
    res = scraper.get("https://huggingface.co/api/models?sort=downloads&direction=-1&limit=2000")
    if res.status_code == 200:
        models = res.json()
        for m in models:
            title = m.get('id', 'Unknown Model').split('/')[-1]
            desc = f"Foundation AI Model by {m.get('author', 'Community')}. Downloads: {m.get('downloads', 0):,}"
            add_link(title, f"https://huggingface.co/{m.get('id')}", "AI Models", desc, "fa-brain")
        print(f"HF Models success. Added chunk.")
    else:
        print("HF Models API rejected limits. Fallback to 500...")
        res = scraper.get("https://huggingface.co/api/models?sort=downloads&direction=-1&limit=500")
        for m in res.json():
            title = m.get('id', 'Unknown Model').split('/')[-1]
            add_link(title, f"https://huggingface.co/{m.get('id')}", "AI Models", f"AI Model by {m.get('author', 'Community')}", "fa-brain")
except Exception as e: print("HF Models Error:", e)

# 2. Hugging Face Spaces (Max Scale)
try:
    print("Executing Deep Extraction: Hugging Face Spaces...")
    res = scraper.get("https://huggingface.co/api/spaces?sort=likes&direction=-1&limit=2000")
    if res.status_code == 200:
        spaces = res.json()
        for s in spaces:
            title = s.get('id', 'Unknown Space').split('/')[-1].replace('-', ' ').title()
            desc = f"Interactive AI Web Application. Likes: {s.get('likes', 0):,}"
            add_link(title, f"https://huggingface.co/spaces/{s.get('id')}", "AI Apps", desc, "fa-robot")
        print(f"HF Spaces success.")
except Exception as e: print("HF Spaces Error:", e)

# 3. There's An AI For That (TAAFT)
try:
    print("Bypassing Cloudflare for TAAFT...")
    res = scraper.get("https://theresanaiforthat.com/")
    if res.status_code == 200:
        # Extract URLs mapping to tools
        tools = re.findall(r'<a[^>]+href="(https://theresanaiforthat\.com/ai/[^"]+/)"[^>]*title="([^"]+)"', res.text)
        for url, title in tools:
            add_link(title, url, "AI Apps", f"Curated AI Tool from There's An AI For That.", "fa-microchip")
        
        # Backup broad extraction
        links = re.findall(r'href="(https://[^"]+)"', res.text)
        for l in links[:200]: # Grab top 200 absolute external URLs found
            if "theresanaiforthat.com" not in l and l not in existing_urls:
                add_link(l.split('//')[-1].split('/')[0], l, "AI Apps", "External AI Resource traced from TAAFT.", "fa-link")
        print("TAAFT Extraction executed.")
except Exception as e: print("TAAFT Error:", e)

# 4. Relevance AI
try:
    print("Scraping Relevance AI ecosystem...")
    res = scraper.get("https://relevanceai.com/")
    if res.status_code == 200:
        add_link("Relevance AI Platform", "https://relevanceai.com/", "AI Apps", "Build custom AI agents to automate your workflows.", "fa-bolt")
        # Extract broader links
        links = re.findall(r'href="(https://[^"]+)"', res.text)
        for l in links:
            if l not in existing_urls and "relevance" in l:
                add_link(f"Relevance AI Component", l, "AI Apps", "A modular endpoint extracted from Relevance AI.", "fa-project-diagram")
        print("Relevance AI Extraction executed.")
except Exception as e: print("Relevance AI Error:", e)

# 5. Jikan Anime (Top 1000)
try:
    print("Executing Deep Extraction: Top 1000 MyAnimeList Tracker...")
    for page in range(1, 41): # 40 pages * 25 = 1000 anime
        try:
            res = scraper.get(f"https://api.jikan.moe/v4/top/anime?page={page}")
            anime_data = res.json()
            for a in anime_data.get('data', []):
                synopsis = a.get('synopsis', '')
                if synopsis: synopsis = synopsis[:120] + "..."
                add_link(a.get('title'), a.get('url'), "Anime", f"Score: {a.get('score')} | {synopsis}", "fa-tv")
            time.sleep(1.1) # Strict compliance with Jikan rate limiting
        except Exception as inner_e:
            break
except Exception as e: print("Jikan Anime Error:", e)

print("Writing massive database overwrite...")
output = f"// Auto-scraped OmniThread Database\nconst omnithreadData = {{\n    resources: {json.dumps(resources, indent=4)}\n}};"
with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)

print(f"MISSION ACCOMPLISHED. Successfully injected {added_total} critical targets.")
print(f"Total database scale reaches absolute maximum: {len(resources)} links.")
