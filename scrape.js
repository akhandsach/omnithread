const https = require('https');
const fs = require('fs');

const targets = [
    { slug: 'megathread-all-purpose', cat: 'All Purpose' },
    { slug: 'megathread-anime', cat: 'Anime' },
    { slug: 'megathread-books', cat: 'Books' },
    { slug: 'megathread-emulators', cat: 'Emulators' },
    { slug: 'megathread-games', cat: 'Games' },
    { slug: 'megathread-mobile', cat: 'Mobile' },
    { slug: 'megathread-movies-and-tv', cat: 'Movies & TV' },
    { slug: 'megathread-music', cat: 'Music' },
    { slug: 'megathread-software', cat: 'Software' },
    { slug: 'megathread-tools', cat: 'Tools' }
];

function fetchRaw(slug) {
    return new Promise((resolve, reject) => {
        const options = {
            hostname: 'rentry.org',
            path: `/${slug}/raw`,
            method: 'GET',
            headers: {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        };

        const req = https.request(options, (res) => {
            let data = '';
            res.on('data', chunk => data += chunk);
            res.on('end', () => resolve(data));
        });

        req.on('error', reject);
        req.end();
    });
}

async function run() {
    let resources = [];
    console.log('Starting massive extraction...');

    for (const t of targets) {
        console.log(`Fetching ${t.cat}...`);
        try {
            const text = await fetchRaw(t.slug);
            const lines = text.split('\n');

            for (let line of lines) {
                line = line.trim();
                const linkRegex = /\[([^\]]+)\]\((https?:\/\/[^\)]+)\)/g;
                let match;
                while ((match = linkRegex.exec(line)) !== null) {
                    let title = match[1].trim();
                    let url = match[2].trim();
                    
                    if (url.includes('rentry.org/megathread') || title.includes('Return to')) continue;

                    let desc = line.replace(match[0], '').trim();
                    desc = desc.replace(/^[\+\-\*\s🐐🔗🧲🌐🔍📑✔️👍🏻📝]+/, '').trim();
                    if (desc.startsWith('/')) desc = desc.substring(1).trim();
                    if (desc.startsWith('•')) desc = desc.substring(1).trim();
                    if (desc.startsWith('➜')) desc = desc.substring(1).trim();
                    if (!desc) desc = `${t.cat} Resource`;

                    // Remove redundant remaining [Title](url) in the description if multiple existed
                    desc = desc.replace(/\[([^\]]+)\]\((https?:\/\/[^\)]+)\)/g, '').trim();

                    let icon = 'fa-link';
                    if (t.cat === 'Games' || t.cat === 'Emulators') icon = 'fa-gamepad';
                    else if (t.cat === 'Software' || t.cat === 'Tools') icon = 'fa-laptop-code';
                    else if (t.cat === 'Anime' || t.cat === 'Movies & TV') icon = 'fa-tv';
                    else if (t.cat === 'Music') icon = 'fa-music';
                    else if (t.cat === 'Books') icon = 'fa-book';
                    else if (t.cat === 'Mobile') icon = 'fa-mobile-screen';

                    resources.push({
                        title: title,
                        url: url,
                        category: t.cat,
                        description: desc,
                        icon: icon
                    });
                }
            }
        } catch (err) {
            console.error(`Failed to scrape ${t.slug}:`, err.message);
        }
    }

    const uniqueResources = resources.filter((res, index, self) =>
        index === self.findIndex((r) => r.url === res.url)
    );

    const output = `// Auto-scraped The Infinite Index Database\nconst megathreadData = {\n    resources: ${JSON.stringify(uniqueResources, null, 4)}\n};`;

    fs.writeFileSync('data.js', output);
    console.log(`Saved ${uniqueResources.length} complete resources to data.js!`);
}

run();
