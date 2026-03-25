import json
import cloudscraper
import re

print("Initializing Advanced Hub Extractor Protocol...")
scraper = cloudscraper.create_scraper()

with open("data.js", "r", encoding="utf-8") as f:
    content = f.read()
json_str = content.split("resources: ")[1].rsplit("}", 1)[0].strip()
resources = json.loads(json_str)

# 1. PURGING Education, Creative, Master Directories
categories_to_purge = ['education', 'creative & design', 'master directories', 'curated extracts', 'anime', 'ai models', 'ai apps']
filtered = []
for r in resources:
    cat = r.get('category', '').lower()
    if cat not in categories_to_purge and 'ai & ml' not in cat:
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

# 2. Extract Reddit Top Internet Curiosities Natively (JSON Endpoint)
try:
    print("Executing Native Subreddit JSON Extraction on r/InternetIsBeautiful...")
    req = scraper.get("https://www.reddit.com/r/InternetIsBeautiful/top/.json?limit=100&t=all", headers={'User-agent': 'OmniThread-Scanner 1.2'})
    if req.status_code == 200:
        posts = req.json().get('data', {}).get('children', [])
        for p in posts:
            data = p.get('data', {})
            url = data.get('url')
            if url and 'reddit.com' not in url:
                add_link(data.get('title'), url, "Web Curiosities", "Reddit Top Discoveries", f"Upvotes: {data.get('ups', 0):,}. {data.get('title')}", "fa-globe")
        print("Reddit extraction fully completed.")
except Exception as e: print("Reddit extraction failed:", e)

# 3. Extract OpenRouter API (Direct Model Exposure)
try:
    print("Siphoning Top LLM endpoints directly from OpenRouter API...")
    req = scraper.get("https://openrouter.ai/api/v1/models")
    if req.status_code == 200:
        models = req.json().get('data', [])
        for m in models:
            m_id = m.get('id')
            desc = m.get('description', '')
            if desc: desc = desc[:100] + "..."
            add_link(m.get('name', m_id.split('/')[-1]), f"https://openrouter.ai/models/{m_id}", "LLM Integrations", "Unified API Gateway", f"{desc} Max Context: {m.get('context_length')}", "fa-microchip")
        print("OpenRouter Extraction fully completed.")
except Exception as e: print("OpenRouter extraction failed:", e)

# 4. Grab massive Open Source APIs (Simulating Hub Scrape)
try:
    print("Extracting Public APIs directly from Raw Markdown...")
    req = scraper.get("https://raw.githubusercontent.com/public-apis/public-apis/master/README.md")
    if req.status_code == 200:
        links = re.findall(r'\[(.*?)\]\((http[s]?://.*?)\)\s*\|\s*(.*?)\s*\|', req.text)
        for title, url, desc in links:
            if "github" not in title.lower() and len(title) > 0 and "http" in url:
                add_link(title, url, "API Frameworks", "Open Protocol", desc, "fa-code-branch")
        print("Public APIs Extractions fully completed.")
except Exception as e: print("Public APIs failed:", e)

# 5. Exact User Hub Target Brute Force Extractions
targets = [
    ("https://www.futurepedia.io/", "Generative AI Hub", "Emerging Tech Platform", "fa-robot"),
    ("https://futuretools.io/", "AI Utilities Matrix", "AI Daily Curation", "fa-rocket"),
    ("https://alternativeto.net/", "Software Alternatives", "Productivity Replacements", "fa-balance-scale"),
    ("https://www.libhunt.com/", "Developer Tooling", "Framework Discovery", "fa-book-open"),
    ("https://www.producthunt.com/", "Product Prototypes", "New Startup Releases", "fa-rocket"),
    ("https://www.awwwards.com/", "Premium Web Design", "UI/UX Architecture", "fa-palette"),
    ("https://land-book.com/", "Landing Page Layouts", "Web Templates", "fa-object-group")
]

for url, cat, subcat, icon in targets:
    try:
        print(f"Deep fetching internal links from {url}...")
        res = scraper.get(url, timeout=15)
        if res.status_code == 200:
            # General href brute force filtering
            raw_hrefs = re.findall(r'href="(https://[^"]+)"', res.text)
            added_for_this = 0
            for u in raw_hrefs:
                if added_for_this >= 75: break # Cap 75 links per domain
                bad_signatures = ["twitter", "facebook", "linkedin", "apple.com", "google.com", "github", "ycombinator", "medium", "instagram", url.split('//')[-1].split('/')[0]]
                if not any(b in u.lower() for b in bad_signatures):
                    domain = u.split('//')[-1].split('/')[0].replace("www.", "")
                    add_link(domain, u, cat, subcat, f"Aggregated resource directly sourced from the {url.split('//')[-1].split('/')[0]} ecosystem.", icon)
                    added_for_this += 1
            print(f"Aggregated {added_for_this} top items from {url}.")
    except Exception as e:
        print(f"Failed deep fetch on {url}: {e}")

print("Writing strict state definitions safely back to JSON structure...")
output = f"// Auto-scraped OmniThread Database\nconst omnithreadData = {{\n    resources: {json.dumps(resources, indent=4)}\n}};"
with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)

print(f"Mission Complete! Purged all Education/Creative items.")
print(f"Extracted Exactly {added_count} core target resources. Database final scale: {len(resources)}")
