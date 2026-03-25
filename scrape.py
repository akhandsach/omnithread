import urllib.request
import json
import re

targets = [
    ("megathread-all-purpose", "All Purpose"),
    ("megathread-anime", "Anime"),
    ("megathread-books", "Books"),
    ("megathread-emulators", "Emulators"),
    ("megathread-games", "Games"),
    ("megathread-mobile", "Mobile"),
    ("megathread-movies-and-tv", "Movies & TV"),
    ("megathread-music", "Music"),
    ("megathread-software", "Software"),
    ("megathread-tools", "Tools")
]

resources = []

# Regex to capture:
# 1: URL
# 2: Title
# 3: Tail inside <h3> (e.g. / Fast File Hosts)
# 4: Description inside the first <li> of the <ul>
pattern = re.compile(
    r'<h3[^>]*>.*?<a class="external" href="([^"]+)".*?>([^<]+)</a>(.*?)</h3>\s*<ul[^>]*>\s*<li[^>]*>(.*?)</li>',
    re.IGNORECASE | re.DOTALL
)

for slug, cat in targets:
    url = f"https://rentry.org/{slug}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response:
            text = response.read().decode('utf-8', errors='ignore')
            
            matches = pattern.finditer(text)
            for match in matches:
                link, title, tail, desc = match.group(1), match.group(2), match.group(3), match.group(4)
                
                # Clean up tail HTML
                tail = re.sub(r'<[^>]+>', '', tail).strip()
                if tail.startswith('/'): tail = tail[1:].strip()
                
                # Clean up desc HTML
                desc = re.sub(r'<[^>]+>', '', desc).strip()
                desc = desc.replace('&amp;', '&').replace('&nbsp;', ' ').replace('&#39;', "'")
                
                # Combine
                if tail:
                    desc = f"{desc} • {tail}"
                    
                icon = "fa-link"
                if cat in ["Games", "Emulators"]: icon = "fa-gamepad"
                elif cat in ["Software", "Tools"]: icon = "fa-laptop-code"
                elif cat in ["Anime", "Movies & TV"]: icon = "fa-tv"
                elif cat in ["Music"]: icon = "fa-music"
                elif cat in ["Books"]: icon = "fa-book"
                elif cat in ["Mobile"]: icon = "fa-mobile-screen"
                
                resources.append({
                    "title": title.strip(),
                    "url": link,
                    "category": cat,
                    "description": desc.strip(),
                    "icon": icon
                })
    except Exception as e:
        print(f"Error for {slug}: {e}")

# Filter duplicates just in case
unique = {r['url']: r for r in resources}.values()

output = f"// Auto-scraped The Infinite Index Database\nconst megathreadData = {{\n    resources: {json.dumps(list(unique), indent=4)}\n}};"

with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)

print(f"Extraction complete! Saved {len(unique)} links.")
