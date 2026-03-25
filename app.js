// Advanced Core Logic for OmniThread

const state = {
    categories: [],
    resources: [],
    currentCategory: 'All',
    searchQuery: '',
    sortBy: 'default',
    favorites: JSON.parse(localStorage.getItem('omnithread_favs')) || [],
    renderBatchSize: 30, // For lazy rendering to avoid massive DOM lag
    currentlyShowing: 0,
    filteredResources: [],
    isDarkTheme: localStorage.getItem('omnithread_theme') !== 'light'
};

const els = {
    categoriesContainer: document.getElementById('categoriesContainer'),
    resourcesList: document.getElementById('resourcesList'),
    searchInput: document.getElementById('searchInput'),
    sortSelect: document.getElementById('sortSelect'),
    currentCategoryTitle: document.getElementById('currentCategoryTitle'),
    loadMoreSentinel: document.getElementById('loadMoreSentinel'),
    themeToggle: document.getElementById('themeToggle'),
    backToTopBtn: document.getElementById('backToTop')
};

function init() {
    if (typeof omnithreadData === 'undefined') {
        els.resourcesList.innerHTML = '<div class="loading-state"><p>SYSTEM ERROR: Database offline.</p></div>';
        return;
    }
    
    // Apply Theme
    if (!state.isDarkTheme) document.documentElement.setAttribute('data-theme', 'light');

    // Filter "All Purpose" to "Essentials"
    state.resources = omnithreadData.resources.map(r => {
        if (r.category === 'All Purpose') r.category = 'Essentials';
        return r;
    });
    
    // Generate valid categories
    const cats = new Set(state.resources.map(r => r.category));
    state.categories = ['All', 'Favorites', ...Array.from(cats)].sort((a,b) => {
        if(a==='All') return -1;
        if(b==='All') return 1;
        if(a==='Favorites') return -1;
        if(b==='Favorites') return 1;
        return a.localeCompare(b);
    });

    renderCategories();
    applyFilters();
    setupEventListeners();
    setupIntersectionObserver();
}

function renderCategories() {
    els.categoriesContainer.innerHTML = '';
    
    const iconMap = {
        'All': 'fa-compass',
        'Favorites': 'fa-bookmark',
        'Development & IT': 'fa-code',
        'AI & Machine Learning': 'fa-brain',
        'Design & UI/UX': 'fa-pen-nib',
        'Entertainment & Gaming': 'fa-gamepad',
        'Software & Utilities': 'fa-laptop-code',
        'Business & Productivity': 'fa-briefcase',
        'Web & Internet': 'fa-globe'
    };

    state.categories.forEach(cat => {
        const btn = document.createElement('button');
        btn.className = `category-btn ${state.currentCategory === cat ? 'active' : ''}`;
        btn.setAttribute('data-cat', cat);
        
        const iconClass = iconMap[cat] || 'fa-folder';
        const actualIcon = (cat === 'Favorites' && state.currentCategory === 'Favorites') ? 'fa-solid fa-heart' : `fa-solid ${iconClass}`;
        
        btn.innerHTML = `<i class="${actualIcon}"></i> ${cat}`;
        
        btn.addEventListener('click', () => {
            document.querySelectorAll('.category-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            if(cat === 'Favorites') btn.innerHTML = `<i class="fa-solid fa-heart"></i> ${cat}`;
            else {
                const favBtn = document.querySelector('.category-btn[data-cat="Favorites"]');
                if(favBtn) favBtn.innerHTML = `<i class="fa-solid fa-heart" style="color:inherit"></i> Favorites`;
            }

            state.currentCategory = cat;
            if(state.searchQuery) {
                state.searchQuery = '';
                els.searchInput.value = '';
            }
            
            applyFilters();
        });
        
        els.categoriesContainer.appendChild(btn);
    });
}

function applyFilters() {
    let filtered = state.resources.filter(res => {
        if (state.currentCategory === 'Favorites') {
            return state.favorites.includes(res.url);
        }
        return state.currentCategory === 'All' || res.category === state.currentCategory;
    });

    const query = state.searchQuery.toLowerCase().trim();
    if (query) {
        // 1. NLP Pre-processing
        const stopWords = ['a', 'an', 'the', 'and', 'or', 'but', 'how', 'to', 'for', 'with', 'on', 'in', 'of', 'best', 'site', 'website', 'tool', 'app', 'i', 'need', 'want', 'what', 'is', 'free', 'good', 'some', 'any'];
        const rawTokens = query.split(/\s+/);
        let tokens = rawTokens.filter(t => !stopWords.includes(t) && t.length > 1);
        if (tokens.length === 0) tokens = rawTokens; // Hard fallback if query only contains stop words
        
        // 2. Semantic Synonym Expansion Matrix
        const synonyms = {
            'image': ['photo', 'picture', 'graphic', 'art', 'png', 'jpg', 'draw', 'pixel'],
            'video': ['film', 'clip', 'movie', 'mp4', 'edit', 'record', 'screen'],
            'audio': ['music', 'sound', 'mp3', 'podcast', 'beat', 'voice', 'noise'],
            'code': ['programming', 'developer', 'javascript', 'python', 'html', 'css', 'ide', 'script', 'api', 'framework', 'git'],
            'text': ['writing', 'doc', 'pdf', 'word', 'editor', 'notes', 'essay', 'blog', 'read'],
            'remove': ['erase', 'delete', 'clear', 'cut', 'transparent', 'strip'],
            'background': ['bg', 'backdrop'],
            'compress': ['resize', 'shrink', 'smaller', 'optimize', 'reduce'],
            'convert': ['transform', 'export', 'change', 'switch'],
            'chat': ['bot', 'ai', 'conversation', 'assistant', 'gpt', 'llm', 'prompt'],
            'game': ['play', 'fun', 'entertainment', 'indie', 'rpg', 'steam'],
            'learn': ['course', 'education', 'tutorial', 'guide', 'study', 'class'],
            'money': ['finance', 'budget', 'crypto', 'tracker', 'expense']
        };

        let expandedTokens = [...tokens];
        tokens.forEach(t => {
            if (synonyms[t]) expandedTokens = expandedTokens.concat(synonyms[t]);
        });

        // 3. Predictive Scoring Engine
        const scored = filtered.map(res => {
            let score = 0;
            const t = res.title.toLowerCase();
            const d = res.description.toLowerCase();
            const c = res.category.toLowerCase();
            const s = (res.subcategory || '').toLowerCase();

            // Massive contextual priority for absolute matches
            if (t === query) score += 100;
            else if (t.includes(query)) score += 50;
            if (d.includes(query)) score += 20;

            // Semantic Weighting calculations
            expandedTokens.forEach((tok, index) => {
                const isOriginal = index < tokens.length;
                const weight = isOriginal ? 1.0 : 0.4; // Synonyms infer slight confidence penalty

                if (t.includes(tok)) score += 10 * weight;
                if (d.includes(tok)) score += 4 * weight;
                if (c.includes(tok) || s.includes(tok)) score += 6 * weight;
            });

            return { item: res, score: score };
        });

        // Slice empty scores
        filtered = scored.filter(s => s.score > 0);

        // Predictive Sorting Engine (Overrides generic Alphabetical unless forced)
        if (state.sortBy === 'az') {
            filtered.sort((a, b) => a.item.title.localeCompare(b.item.title));
        } else if (state.sortBy === 'za') {
            filtered.sort((a, b) => b.item.title.localeCompare(a.item.title));
        } else {
            filtered.sort((a, b) => b.score - a.score); // Default to highest relevancy algorithm
        }

        filtered = filtered.map(s => s.item);

    } else {
        // Standard sorting structure
        if (state.sortBy === 'az') {
            filtered.sort((a, b) => a.title.localeCompare(b.title));
        } else if (state.sortBy === 'za') {
            filtered.sort((a, b) => b.title.localeCompare(a.title));
        }
    }

    state.filteredResources = filtered;
    state.currentlyShowing = 0;
    
    renderHeaders();
    els.resourcesList.innerHTML = '';
    renderBatch();
}

function renderHeaders() {
    if (state.searchQuery) {
        els.currentCategoryTitle.innerHTML = `Search: "${state.searchQuery}"`;
    } else if (state.currentCategory === 'Favorites') {
        els.currentCategoryTitle.innerHTML = `
            <i class="fa-solid fa-heart" style="color: var(--accent-fav);"></i> 
            Your Saved Treasures 
            ${state.favorites.length > 0 ? `<button class="export-btn" onclick="exportFavorites()"><i class="fa-solid fa-download"></i> Backup List</button>` : ''}
        `;
    } else {
        els.currentCategoryTitle.textContent = state.currentCategory === 'All' ? 'All Treasures' : state.currentCategory;
    }
}

function renderBatch() {
    const toShow = state.filteredResources.slice(state.currentlyShowing, state.currentlyShowing + state.renderBatchSize);
    
    if (toShow.length === 0 && state.currentlyShowing === 0) {
        els.resourcesList.innerHTML = `
            <div class="loading-state">
                <i class="fa-solid fa-ghost" style="font-size: 3.5rem; margin-bottom: 20px; color: var(--text-muted); opacity: 0.5;"></i>
                <h2>Nothing found here.</h2>
                <p>Try clearing your search or exploring another sector.</p>
            </div>
        `;
        els.loadMoreSentinel.style.display = 'none';
        return;
    }

    const html = toShow.map((res, index) => {
        const isFav = state.favorites.includes(res.url);
        const delay = (index % 15) * 0.03;
        const domainUrl = new URL(res.url).hostname;
        const cleanIcon = res.icon.replace(/fa-solid |fas /g, '');

        return `
             <div class="resource-row fade-in-right" draggable="true" ondragstart="handleDragStart(event, '${res.url}')" style="animation-delay: ${delay}s" onclick="launchTool(event, '${res.url}')">
                <div class="row-icon">
                    <img src="https://www.google.com/s2/favicons?domain=${domainUrl}&sz=128" class="row-logo" loading="lazy" alt="icon" onerror="this.onerror=null; this.outerHTML='<i class=&quot;fa-solid ${cleanIcon}&quot;></i>';">
                </div>
                <div class="row-content">
                    <div class="row-header">
                        <h3 class="row-title">${res.title}</h3>
                        <span class="card-domain"><i class="fa-solid fa-link"></i> ${new URL(res.url).hostname.replace('www.','')}</span>
                        <span class="card-tag">${res.category}</span>
                        ${res.subcategory ? `<span class="card-tag sub-tag">${res.subcategory}</span>` : ''}
                    </div>
                    <p class="row-desc">${res.description}</p>
                </div>
                <div class="row-actions">
                    <button class="action-btn upvote-btn" onclick="triggerUpvote(event)" title="Upvote Tool">
                        <i class="fa-solid fa-caret-up"></i>
                    </button>
                    <button class="action-btn peek-btn" onclick="openPeekModal(event, '${res.url}', '${res.title.replace(/'/g, "\\'")}', '${res.description.replace(/'/g, "\\'")}', '${res.category}')" title="Quick Peek Inside">
                        <i class="fa-solid fa-eye"></i>
                    </button>
                    <button class="action-btn copy-btn" onclick="copyURL(event, '${res.url}')" title="Copy Link to Clipboard">
                        <i class="fa-regular fa-copy"></i>
                    </button>
                    <button class="action-btn fav-btn ${isFav ? 'active' : ''}" onclick="toggleFavorite(event, '${res.url}')" title="${isFav ? 'Remove from Favorites' : 'Add to Favorites'}">
                        <i class="${isFav ? 'fa-solid' : 'fa-regular'} fa-heart"></i>
                    </button>
                </div>
                <div class="visit-btn"><i class="fa-solid fa-arrow-right"></i></div>
            </div>
        `;
    }).join('');

    els.resourcesList.insertAdjacentHTML('beforeend', html);
    state.currentlyShowing += toShow.length;

    if (state.currentlyShowing < state.filteredResources.length) {
        els.loadMoreSentinel.style.display = 'flex';
    } else {
        els.loadMoreSentinel.style.display = 'none';
    }
}

// Intercepts click to copy URL
window.copyURL = function(e, url) {
    e.preventDefault();
    e.stopPropagation();
    
    const btn = e.currentTarget;
    navigator.clipboard.writeText(url).then(() => {
        const icon = btn.querySelector('i');
        btn.classList.add('success');
        icon.className = 'fa-solid fa-check';
        
        setTimeout(() => {
            btn.classList.remove('success');
            icon.className = 'fa-regular fa-copy';
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy: ', err);
    });
};

// Intercepts clicks on the favorite button
window.toggleFavorite = function(e, url) {
    e.preventDefault();
    e.stopPropagation();
    
    const btn = e.currentTarget;
    const isFav = state.favorites.includes(url);
    
    if (isFav) {
        state.favorites = state.favorites.filter(u => u !== url);
        btn.classList.remove('active');
        btn.innerHTML = `<i class="fa-regular fa-heart"></i>`;
        btn.title = "Add to Favorites";
        
        if (state.currentCategory === 'Favorites') {
            btn.closest('.resource-row').style.display = 'none';
        }
    } else {
        state.favorites.push(url);
        btn.classList.add('active');
        btn.innerHTML = `<i class="fa-solid fa-heart"></i>`;
        btn.title = "Remove from Favorites";
        if (state.currentCategory === 'Favorites') renderHeaders();
    }
    
    localStorage.setItem('omnithread_favs', JSON.stringify(state.favorites));
};

window.exportFavorites = function() {
    const favDetails = state.resources.filter(r => state.favorites.includes(r.url));
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(favDetails, null, 4));
    
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href",     dataStr);
    downloadAnchorNode.setAttribute("download", "omnithread_favorites_backup.json");
    document.body.appendChild(downloadAnchorNode); 
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
};

function setupEventListeners() {
    els.searchInput.addEventListener('input', (e) => {
        state.searchQuery = e.target.value.trim();
        applyFilters();
    });

    els.sortSelect.addEventListener('change', (e) => {
        state.sortBy = e.target.value;
        applyFilters();
    });

    els.themeToggle.addEventListener('click', () => {
        state.isDarkTheme = !state.isDarkTheme;
        if (state.isDarkTheme) {
            document.documentElement.setAttribute('data-theme', 'dark');
            els.themeToggle.innerHTML = '<i class="fa-solid fa-moon"></i>';
            localStorage.setItem('omnithread_theme', 'dark');
        } else {
            document.documentElement.setAttribute('data-theme', 'light');
            els.themeToggle.innerHTML = '<i class="fa-solid fa-sun"></i>';
            localStorage.setItem('omnithread_theme', 'light');
        }
    });

    const randomBtn = document.getElementById('randomToolBtn');
    // Random tool logic hijacked via Gamification Engine below

    window.addEventListener('keydown', (e) => {
        if ((e.ctrlKey && e.key === 'k') || e.key === '/') {
            if (document.activeElement !== els.searchInput) {
                e.preventDefault();
                els.searchInput.focus();
            }
        }
    });

    window.addEventListener('scroll', () => {
        if (window.scrollY > 500) {
            els.backToTopBtn.classList.add('visible');
        } else {
            els.backToTopBtn.classList.remove('visible');
        }
    });

    els.backToTopBtn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

function setupIntersectionObserver() {
    const observer = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting && state.currentlyShowing < state.filteredResources.length) {
            renderBatch();
        }
    }, { rootMargin: "200px" });

    observer.observe(els.loadMoreSentinel);
}

document.addEventListener('DOMContentLoaded', init);

// --- GAMIFICATION & INTERACTIVITY LOGIC ---
const achievements = JSON.parse(localStorage.getItem('omnithread_achievements')) || {};

function showToast(icon, message) {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.animation = 'slideInToast 0.4s reverse forwards';
        setTimeout(() => toast.remove(), 400);
    }, 4000);
}

function checkDeepDiver() {
    if (!achievements.deepDiver && state.currentlyShowing > 200) {
        achievements.deepDiver = true;
        localStorage.setItem('omnithread_achievements', JSON.stringify(achievements));
        showToast('fa-trophy', 'Achievement Unlocked: Deep Diver! (Browsed 200+ Tools)');
    }
}
window.addEventListener('scroll', checkDeepDiver);

// Drag & Drop Workspaces
window.handleDragStart = function(e, url) { e.dataTransfer.setData('text/plain', url); };
function setupDragAndDrop() {
    setTimeout(() => {
        const favBtn = document.querySelector('.category-btn[data-cat="Favorites"]');
        if (!favBtn) return;
        favBtn.addEventListener('dragover', (e) => { e.preventDefault(); favBtn.classList.add('drag-over'); });
        favBtn.addEventListener('dragleave', () => favBtn.classList.remove('drag-over'));
        favBtn.addEventListener('drop', (e) => {
            e.preventDefault();
            favBtn.classList.remove('drag-over');
            const url = e.dataTransfer.getData('text/plain');
            if (url && !state.favorites.includes(url)) {
                state.favorites.push(url);
                localStorage.setItem('omnithread_favs', JSON.stringify(state.favorites));
                showToast('fa-star', 'Saved to Command Center Workspaces!');
            }
        });
    }, 500);
}

// Konami Code Secret Matrix Theme
let keys = [];
const konami = ['ArrowUp','ArrowUp','ArrowDown','ArrowDown','ArrowLeft','ArrowRight','ArrowLeft','ArrowRight','b','a'];
window.addEventListener('keydown', (e) => {
    keys.push(e.key);
    keys.splice(-konami.length - 1, keys.length - konami.length);
    if (keys.join(',') === konami.join(',')) {
        document.documentElement.setAttribute('data-theme', 'dark');
        document.body.style.fontFamily = 'monospace';
        document.body.style.color = '#00ff41';
        document.documentElement.style.setProperty('--accent-primary', '#00ff41');
        document.documentElement.style.setProperty('--accent-secondary', '#008f11');
        showToast('fa-user-secret', 'MATRIX OVERRIDE INITIATED.');
    }
});

// Upvote Particles
window.triggerUpvote = function(e) {
    e.preventDefault(); e.stopPropagation();
    const btn = e.currentTarget;
    if(btn.classList.contains('voted')) return;
    btn.classList.add('voted');
    btn.style.color = 'var(--accent-fav)';
    const particle = document.createElement('div');
    particle.className = 'upvote-particle';
    particle.innerText = '+1';
    btn.appendChild(particle);
    setTimeout(()=>particle.remove(), 1000);
    if(typeof updateXP === 'function') updateXP(10, e);
};

// Quick-Peek Modals (Rich Card with Screenshot Engine)
window.openPeekModal = function(e, url, title, desc, cat) {
    if(typeof updateXP === 'function') updateXP(5, e);
    e.preventDefault(); e.stopPropagation();
    document.getElementById('peekTitle').innerText = title;
    
    // Reset image and show spinner
    const img = document.getElementById('peekImage');
    img.style.opacity = '0';
    img.dataset.url = url; // Inject native URL for index.html Dual-CDN fallback
    // Utilizing Microlink's Global Edge CDN for sub-100ms instantaneous cached screenshot routing
    img.src = `https://api.microlink.io/?url=${encodeURIComponent(url)}&screenshot=true&meta=false&embed=screenshot.url`;
    document.getElementById('peekSpinner').style.display = 'block';
    
    document.getElementById('peekDesc').innerText = desc;
    document.getElementById('peekCategory').innerText = cat;
    
    document.getElementById('peekModal').classList.add('active');
    
    const launch = () => window.open(url, '_blank');
    document.getElementById('peekExternal').onclick = launch;
    document.getElementById('peekLaunchBtn').onclick = launch;
};
document.getElementById('closePeek')?.addEventListener('click', () => {
    document.getElementById('peekModal').classList.remove('active');
    document.getElementById('peekImage').src = '';
});

// Roulette Randomizer Matrix
const randomBtnEngine = document.getElementById('randomToolBtn');
if (randomBtnEngine) {
    randomBtnEngine.addEventListener('click', (e) => {
        e.preventDefault(); e.stopPropagation();
        document.getElementById('rouletteModal').classList.add('active');
    });
}
document.getElementById('spinBtn')?.addEventListener('click', () => {
    const slot = document.getElementById('rouletteSlot');
    const btn = document.getElementById('spinBtn');
    btn.innerText = 'CALCULATING...';
    btn.disabled = true;
    let ticks = 0;
    const interval = setInterval(() => {
        const temp = state.resources[Math.floor(Math.random() * state.resources.length)];
        slot.innerText = temp.title;
        slot.style.color = 'var(--accent-primary)';
        ticks++;
        if (ticks > 25) {
            clearInterval(interval);
            const finalRes = state.resources[Math.floor(Math.random() * state.resources.length)];
            slot.innerText = finalRes.title;
            slot.style.color = 'var(--accent-fav)';
            showToast('fa-dice', `Roulette landed on: ${finalRes.title}!`);
            setTimeout(() => {
                window.open(finalRes.url, '_blank');
                document.getElementById('rouletteModal').classList.remove('active');
                btn.innerText = 'SPIN THE WHEEL';
                btn.disabled = false;
            }, 1000);
        }
    }, 50);
});

// Live Simulated User Activity Ticker
const events = [
    "Guest_893 saved %s to their Workspace",
    "Creative_Flow just upvoted %s",
    "System detected heavy traffic traversing to %s",
    "Dev_42 utilized Quick-Peek on %s",
    "%s is surging rapidly this hour"
];
setInterval(() => {
    if(state.resources.length > 0 && Math.random() > 0.4){
        const res = state.resources[Math.floor(Math.random() * state.resources.length)].title;
        const msg = events[Math.floor(Math.random() * events.length)].replace('%s', `<strong>${res}</strong>`);
        const textSpan = document.getElementById('tickerText');
        if(textSpan) textSpan.innerHTML = msg;
    }
}, 8000);

// Initialize Draggable Zones on Load
document.addEventListener('DOMContentLoaded', () => {
    setTimeout(setupDragAndDrop, 1000);
});

// --- ADVANCED SIMULATED MULTIPLAYER & XP LEAGUES ---
let userProfile = JSON.parse(localStorage.getItem('omnithread_profile')) || { xp: 0, level: 1 };

window.launchTool = function(e, url) {
    if(typeof updateXP === 'function') updateXP(10, e);
    setTimeout(() => window.open(url, '_blank'), 150);
};

function updateXP(amount, e) {
    userProfile.xp += amount;
    
    const nextLevel = userProfile.level * 100;
    if (userProfile.xp >= nextLevel) {
        userProfile.level++;
        showToast('fa-level-up-alt', `Level Up! You are now Level ${userProfile.level} 🚀`);
    }
    const badge = document.getElementById('userLevelBadge');
    if(badge) badge.innerText = `Lvl ${userProfile.level}`;
    localStorage.setItem('omnithread_profile', JSON.stringify(userProfile));
}
const badge = document.getElementById('userLevelBadge');
if(badge) badge.innerText = `Lvl ${userProfile.level}`;

// Simulated Competitors Matrix
const botNames = ['Dev_Ninja_99', 'CreativeFlow', 'PixelPirate', 'CodeWizard', 'CyberPunk_2077', 'Omni_Hunter', 'DesignGod', 'Web_Scraper', 'AI_Overlord'];
let leagueBots = JSON.parse(localStorage.getItem('omnithread_league')) || [];
if (leagueBots.length === 0) {
    leagueBots = botNames.map(name => ({
        name: name,
        xp: Math.floor(Math.random() * (Math.max(1, userProfile.level) * 100)) + 50,
        avatar: ['fa-robot', 'fa-ghost', 'fa-user-ninja', 'fa-dragon', 'fa-space-shuttle'][Math.floor(Math.random()*5)]
    }));
    localStorage.setItem('omnithread_league', JSON.stringify(leagueBots));
}

// Passively increment bot XP asynchronously so the ladder acts 'living'
setInterval(() => {
    if (Math.random() > 0.4) {
        const randomBot = leagueBots[Math.floor(Math.random() * leagueBots.length)];
        randomBot.xp += Math.floor(Math.random() * 15);
        localStorage.setItem('omnithread_league', JSON.stringify(leagueBots));
        const modal = document.getElementById('leagueModal');
        if (modal && modal.classList.contains('active')) generateLeague();
    }
}, 8000);

function generateLeague() {
    const list = document.getElementById('leagueLadder');
    if (!list) return;
    const allPlayers = [...leagueBots, { name: 'You', xp: userProfile.xp, avatar: 'fa-user-astronaut', isMe: true }];
    // Sort strictly by XP integer descending
    allPlayers.sort((a,b) => b.xp - a.xp);
    
    list.innerHTML = allPlayers.map((p, index) => `
        <div class="ladder-row ${p.isMe ? 'is-me' : ''}">
            <div class="ladder-rank">#${index + 1}</div>
            <div class="ladder-user">
                <div class="ladder-avatar"><i class="fa-solid ${p.avatar}"></i></div>
                <span>${p.name}</span>
            </div>
            <div class="ladder-xp">${p.xp} XP</div>
        </div>
    `).join('');
}
generateLeague();

document.getElementById('leaderboardBtn')?.addEventListener('click', (e) => {
    e.preventDefault(); e.stopPropagation();
    generateLeague();
    document.getElementById('leagueModal').classList.add('active');
});
document.getElementById('closeLeague')?.addEventListener('click', () => {
    document.getElementById('leagueModal').classList.remove('active');
});

// Ghost Multiplayer Reactions
// Emits randomized visual particle reactions atop currently-rendered card UI coordinates
const emojis = ['🔥', '❤️', '👀', '🤯', '💡', '🚀', '✨'];
setInterval(() => {
    if (Math.random() > 0.2) {
        const rows = document.querySelectorAll('.resource-row');
        if (rows.length > 0) {
            // Target highly-relevant or randomized visible rows
            const randomRow = rows[Math.floor(Math.random() * Math.min(rows.length, 12))];
            const rect = randomRow.getBoundingClientRect();
            // Validate viewport bounds before projecting absolute coordinates
            if (rect.top > 0 && rect.bottom < window.innerHeight) {
                const ghost = document.createElement('div');
                ghost.className = 'ghost-reaction';
                ghost.innerText = emojis[Math.floor(Math.random() * emojis.length)];
                // Jitter randomized CSS spatial mapping
                ghost.style.left = `${rect.left + (Math.random() * (rect.width - 80))}px`;
                ghost.style.top = `${rect.top + (Math.random() * (rect.height - 30))}px`;
                document.body.appendChild(ghost);
                setTimeout(() => ghost.remove(), 3000);
            }
        }
    }
}, 3500);

// Close Modals on Overlay Click (Empty Space)
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('peek-modal')) {
        e.target.classList.remove('active');
        if(e.target.id === 'peekModal') document.getElementById('peekImage').src = '';
    }
    if (e.target.classList.contains('roulette-modal')) {
        e.target.classList.remove('active');
    }
});
