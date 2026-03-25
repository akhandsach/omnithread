import urllib.request
import json
import time

print("Loading OmniThread Database...")
with open("data.js", "r", encoding="utf-8") as f:
    content = f.read()

json_str = content.split("resources: ")[1].rsplit("}", 1)[0].strip()
resources = json.loads(json_str)
existing_urls = {r['url'] for r in resources}
added = 0

def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

# 1. Hugging Face Models (Top 500 Trending)
try:
    print("Fetching Top 500 Trending Hugging Face Models...")
    models = fetch_json("https://huggingface.co/api/models?sort=trending&limit=500")
    for m in models:
        url = f"https://huggingface.co/{m.get('id')}"
        if url not in existing_urls:
            title = m.get('id').split('/')[-1]
            downloads = m.get('downloads', 0)
            resources.append({
                "title": title,
                "url": url,
                "category": "AI Models",
                "description": f"Trending Foundation Model by {m.get('author', 'Community')}. Monthly Downloads: {downloads:,}",
                "icon": "fa-brain"
            })
            existing_urls.add(url)
            added += 1
except Exception as e: print("HF Models Error:", e)

# 2. Hugging Face Spaces (Top 500 Likes)
try:
    print("Fetching Top 500 Hugging Face Spaces (Apps)...")
    spaces = fetch_json("https://huggingface.co/api/spaces?sort=likes&limit=500")
    for s in spaces:
        url = f"https://huggingface.co/spaces/{s.get('id')}"
        if url not in existing_urls:
            title = s.get('id').split('/')[-1]
            resources.append({
                "title": title.replace('-', ' ').title(),
                "url": url,
                "category": "AI Apps",
                "description": f"Featured AI Web Application Space. Likes: {s.get('likes', 0):,}",
                "icon": "fa-robot"
            })
            existing_urls.add(url)
            added += 1
except Exception as e: print("HF Spaces Error:", e)

# 3. Top Anime (Jikan API)
try:
    print("Fetching Top 250 Anime from Jikan/MyAnimeList...")
    for page in range(1, 11): # 10 pages * 25 = 250 anime
        try:
            anime_data = fetch_json(f"https://api.jikan.moe/v4/top/anime?page={page}")
            for a in anime_data.get('data', []):
                url = a.get('url')
                if url not in existing_urls:
                    synopsis = a.get('synopsis', '')
                    if synopsis:
                        synopsis = synopsis[:120] + "..."
                    else:
                        synopsis = "A critically acclaimed anime."
                    
                    resources.append({
                        "title": a.get('title'),
                        "url": url,
                        "category": "Anime",
                        "description": f"Score: {a.get('score')} | {synopsis}",
                        "icon": "fa-tv"
                    })
                    existing_urls.add(url)
                    added += 1
            time.sleep(0.5) # rate limit prevention
        except Exception as inner_e:
            print(f"Jikan Page {page} Error: {inner_e}")
            break
except Exception as e: print("Jikan Anime Error:", e)

# Write output safely
print("Writing data...")
output = f"// Auto-scraped OmniThread Database\nconst megathreadData = {{\n    resources: {json.dumps(resources, indent=4)}\n}};"
with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)

print(f"Extraction complete! Added {added} ultra-premium items. Total links now: {len(resources)}")
