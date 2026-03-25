import urllib.request
import re
import json

print("Starting to expand the dataset...")

# 1. Read existing data
with open("data.js", "r", encoding="utf-8") as f:
    content = f.read()

json_str = content.split("resources: ")[1].rsplit("}", 1)[0].strip()
resources = json.loads(json_str)

# Map "All Purpose"
for r in resources:
    if r.get("category") == "All Purpose":
        r["category"] = "Essentials"

# 2. Scrape Free-for-Dev
try:
    print("Fetching Free-For-Dev awesome list...")
    url = "https://raw.githubusercontent.com/ripienaar/free-for-dev/master/README.md"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    html = urllib.request.urlopen(req).read().decode('utf-8')
    
    # Match markdown list items
    pattern = re.compile(r'^\*\s+\[(.*?)\]\((http.*?)\)\s*[-:]?\s*(.*)$', re.MULTILINE)
    matches = pattern.findall(html)
    
    added_dev = 0
    for title, link, desc in matches:
        desc = re.sub(r'<[^>]+>', '', desc).strip()
        desc = desc.replace("&mdash;", "").replace("&ndash;", "").strip()
        
        resources.append({
            "title": title.strip(),
            "url": link.strip(),
            "category": "Developer Tools",
            "description": desc if desc else "A powerful free tool for developers and IT engineers.",
            "icon": "fa-code"
        })
        added_dev += 1
    print(f"Added {added_dev} developer tools.")
except Exception as e:
    print("Error scraping Free-For-Dev", e)


# 3. Add Top curated AI, Education, and Creative Tools
curated_tools = [
    {"title": "ChatGPT", "url": "https://chat.openai.com", "category": "AI & ML", "description": "Cutting-edge conversational AI by OpenAI.", "icon": "fa-robot"},
    {"title": "Claude", "url": "https://claude.ai", "category": "AI & ML", "description": "Highly capable AI assistant by Anthropic.", "icon": "fa-brain"},
    {"title": "Hugging Face", "url": "https://huggingface.co", "category": "AI & ML", "description": "The open-source AI community building the future.", "icon": "fa-face-smile"},
    {"title": "Midjourney", "url": "https://midjourney.com", "category": "AI & ML", "description": "Breathtaking AI image generation capabilities.", "icon": "fa-image"},
    {"title": "Perplexity", "url": "https://perplexity.ai", "category": "AI & ML", "description": "Advanced AI-powered discovery and search engine.", "icon": "fa-magnifying-glass"},
    {"title": "Khan Academy", "url": "https://khanacademy.org", "category": "Education", "description": "Free, world-class education for anyone, anywhere.", "icon": "fa-graduation-cap"},
    {"title": "Coursera", "url": "https://coursera.org", "category": "Education", "description": "Learn without limits from top university programs.", "icon": "fa-book-open"},
    {"title": "MIT OpenCourseWare", "url": "https://ocw.mit.edu", "category": "Education", "description": "A free web-based publication of virtually all MIT course content.", "icon": "fa-university"},
    {"title": "Duolingo", "url": "https://duolingo.com", "category": "Education", "description": "The world's best, free way to learn a new language.", "icon": "fa-language"},
    {"title": "Project Gutenberg", "url": "https://gutenberg.org", "category": "Books", "description": "A massive open library of over 70,000 free eBooks.", "icon": "fa-book"},
    {"title": "Blender", "url": "https://blender.org", "category": "Creative & Design", "description": "Free and open source 3D creation suite.", "icon": "fa-cube"},
    {"title": "Figma", "url": "https://figma.com", "category": "Creative & Design", "description": "The collaborative interface design tool.", "icon": "fa-pen-nib"},
    {"title": "Canva", "url": "https://canva.com", "category": "Creative & Design", "description": "Free design tool for presentations, video, social media.", "icon": "fa-palette"},
    {"title": "DaVinci Resolve", "url": "https://www.blackmagicdesign.com/products/davinciresolve", "category": "Creative & Design", "description": "Hollywood's top free video editing and color correction software.", "icon": "fa-video"}
]

resources.extend(curated_tools)

# Remove duplicates by URL safely
seen = set()
unique = []
for r in resources:
    if r['url'] not in seen:
        seen.add(r['url'])
        unique.append(r)

output = f"// Auto-scraped The Infinite Index Database\nconst megathreadData = {{\n    resources: {json.dumps(unique, indent=4)}\n}};"

with open("data.js", "w", encoding="utf-8") as f:
    f.write(output)
print(f"Extraction complete! Total unique links in database: {len(unique)}")
