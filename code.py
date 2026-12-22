from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get("INFLUENCER_SECRET_KEY", "dev-secret-change-me")
DB_PATH = "influencers.db"

# সম্পূর্ণ কার্যক্ষম এবং স্ক্রিনশটের সাথে হুবহু মিল রেখে বানানো Discovery & Filter UI
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Discovery - Influencer Finder Pro</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
</head>
<body class="bg-slate-50 text-slate-800 font-sans flex h-screen overflow-hidden">

    <!-- Sidebar -->
    <aside class="w-16 bg-white border-r border-slate-200 flex flex-col items-center py-5 gap-6 z-10">
        <div class="w-10 h-10 bg-indigo-600 rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-md">⚡</div>
        <div class="flex flex-col gap-4 text-slate-400">
            <a href="/" class="p-2.5 hover:bg-slate-100 rounded-xl text-indigo-600 bg-indigo-50"><i data-lucide="home" class="w-5 h-5"></i></a>
            <a href="/" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="compass" class="w-5 h-5"></i></a>
            <a href="/" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="users" class="w-5 h-5"></i></a>
            <a href="/" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="bookmark" class="w-5 h-5"></i></a>
            <a href="/" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="mail" class="w-5 h-5"></i></a>
            <a href="/" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="bar-chart-2" class="w-5 h-5"></i></a>
        </div>
    </aside>

    <!-- Main Content Area -->
    <div class="flex-1 flex flex-col overflow-hidden">

        <!-- Top Navigation Bar -->
        <header class="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8 z-10">
            <div class="flex items-center gap-3">
                <h1 class="text-xl font-bold text-slate-900 tracking-tight">Discovery</h1>
                <span class="text-xs bg-indigo-50 text-indigo-700 px-2.5 py-0.5 rounded-full font-semibold border border-indigo-100">Pro</span>
            </div>
            <div class="flex items-center gap-4">
                <div class="bg-slate-900 text-white px-3 py-1 rounded-full text-xs font-semibold flex items-center gap-2">
                    <span>📋</span> 7 Pending tasks
                </div>
                <div class="w-8 h-8 rounded-full bg-indigo-600 text-white flex items-center justify-center font-bold text-sm shadow">
                    J
                </div>
            </div>
        </header>

        <!-- Content Body -->
        <main class="flex-1 overflow-y-auto p-8 bg-slate-50">

            <!-- Discovery Filter Section (Matching Screenshot) -->
            <div class="bg-white rounded-2xl border border-slate-200 p-6 mb-8 shadow-sm">

                <!-- Search Keywords & Active Filter Pills Top Bar -->
                <form method="GET" action="/" id="filterForm">
                    <div class="mb-4">
                        <div class="relative">
                            <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-400">🔍</span>
                            <input type="text" name="q" value="{{ query }}" placeholder="Keywords: fashion, design, marketing, name..." class="w-full pl-10 pr-24 py-3 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium focus:outline-none focus:ring-2 focus:ring-indigo-500">
                            <button type="submit" class="absolute right-2 top-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold px-4 py-1.5 rounded-lg transition">Filter</button>
                        </div>
                    </div>

                    <!-- Active Filter Pills -->
                    <div class="flex flex-wrap items-center gap-2 mb-6">
                        <span class="text-xs text-slate-400 font-medium">Active filters:</span>
                        {% if sel_category %}
                        <span class="bg-slate-100 border border-slate-200 text-slate-700 text-xs px-3 py-1 rounded-full flex items-center gap-2">
                            Category: <strong>{{ sel_category }}</strong> <a href="/?q={{ query }}" class="text-slate-400 hover:text-red-500">✕</a>
                        </span>
                        {% endif %}
                        {% if sel_location %}
                        <span class="bg-slate-100 border border-slate-200 text-slate-700 text-xs px-3 py-1 rounded-full flex items-center gap-2">
                            Location: <strong>{{ sel_location }}</strong> <a href="/?q={{ query }}" class="text-slate-400 hover:text-red-500">✕</a>
                        </span>
                        {% endif %}
                        {% if sel_platform %}
                        <span class="bg-slate-100 border border-slate-200 text-slate-700 text-xs px-3 py-1 rounded-full flex items-center gap-2">
                            Platform: <strong>{{ sel_platform }}</strong> <a href="/?q={{ query }}" class="text-slate-400 hover:text-red-500">✕</a>
                        </span>
                        {% endif %}
                        <a href="/" class="text-xs text-indigo-600 hover:underline font-medium ml-2">Clear all</a>
                    </div>

                    <!-- Search Filters Grid (Screenshot layout) -->
                    <div class="text-xs font-bold text-slate-700 mb-3 flex items-center justify-between">
                        <span>Search filters</span>
                        <a href="/" class="text-indigo-600 hover:underline font-medium">Clear filters</a>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
                        <!-- Category -->
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Category</label>
                            <input type="text" name="category" value="{{ sel_category }}" placeholder="e.g. Beauty, Tech" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                        </div>
                        <!-- Location -->
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Location</label>
                            <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. New York, Dhaka" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                        </div>
                        <!-- Platform / Account Type -->
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Platform</label>
                            <select name="platform" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                                <option value="">All Platforms</option>
                                <option value="Instagram" {% if sel_platform == 'Instagram' %}selected{% endif %}>Instagram</option>
                                <option value="YouTube" {% if sel_platform == 'YouTube' %}selected{% endif %}>YouTube</option>
                                <option value="TikTok" {% if sel_platform == 'TikTok' %}selected{% endif %}>TikTok</option>
                                <option value="LinkedIn" {% if sel_platform == 'LinkedIn' %}selected{% endif %}>LinkedIn</option>
                            </select>
                        </div>
                        <!-- Number of followers -->
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Min Followers</label>
                            <input type="number" name="min_followers" value="{{ min_followers }}" placeholder="e.g. 10000" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                        </div>
                    </div>

                    <div class="flex justify-end gap-3 pt-3 border-t border-slate-100">
                        <button type="submit" class="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold px-6 py-2.5 rounded-xl text-xs shadow-sm transition flex items-center gap-2">
                            🔍 Search Creators
                        </button>
                    </div>
                </form>
            </div>

            <!-- Add Influencer Quick Card -->
            <div class="bg-white rounded-2xl border border-slate-200 p-6 mb-8 shadow-sm">
                <h3 class="text-sm font-bold text-slate-800 mb-4">➕ নতুন ইনফ্লুয়েন্সার যোগ করুন</h3>
                <form action="/add" method="POST" class="grid grid-cols-1 md:grid-cols-5 gap-3">
                    <input type="text" name="name" placeholder="নাম (যেমন: John Doe)" required class="border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                    <input type="text" name="handle" placeholder="হ্যান্ডেল (@username)" required class="border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                    <input type="text" name="category" placeholder="ক্যাটাগরি (যেমন: Beauty)" required class="border border-slate-200 rounded-xl px-3.5 py-2 text-xs focus:outline-none bg-slate-50/50">
                    <input type="text" name="location" placeholder="লোকেশন (যেমন: New York)" required class="border border-slate-200 rounded-xl px-3.5 py-2 text-xs focus:outline-none bg-slate-50/50">
                    <select name="platform" class="border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                        <option value="Instagram">Instagram</option>
                        <option value="YouTube">YouTube</option>
                        <option value="TikTok">TikTok</option>
                    </select>
                    <input type="number" name="followers" placeholder="ফলোয়ার সংখ্যা (যেমন: 50000)" required class="border border-slate-200 rounded-xl px-3.5 py-2 text-xs focus:outline-none bg-slate-50/50 md:col-span-2">
                    <input type="text" name="email" placeholder="ইমেইল (ঐচ্ছিক)" class="border border-slate-200 rounded-xl px-3.5 py-2 text-xs focus:outline-none bg-slate-50/50 md:col-span-2">
                    <button type="submit" class="bg-slate-900 hover:bg-slate-800 text-white font-semibold px-4 py-2 rounded-xl text-xs shadow transition">
                        সংরক্ষণ করুন
                    </button>
                </form>
            </div>

            <!-- Results Table Header & Stats -->
            <div class="flex justify-between items-center mb-4">
                <div class="text-sm font-semibold text-slate-700">
                    ফলাফল: <span class="text-indigo-600 font-bold">{{ influencers|length }} জন</span> ক্রিয়েটর পাওয়া গেছে
                </div>
            </div>

            <!-- Table Section -->
            <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden mb-12">
                <table class="w-full text-sm text-left border-collapse">
                    <thead class="bg-slate-50/80 border-b border-slate-200 text-slate-500 text-xs uppercase tracking-wider">
                        <tr>
                            <th class="p-4 font-semibold">Creator</th>
                            <th class="p-4 font-semibold">Category</th>
                            <th class="p-4 font-semibold">Location</th>
                            <th class="p-4 font-semibold">Platform</th>
                            <th class="p-4 font-semibold">Followers</th>
                            <th class="p-4 font-semibold">Email</th>
                            <th class="p-4 font-semibold text-right">Action</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {% for inf in influencers %}
                        <tr class="hover:bg-slate-50/80 transition">
                            <td class="p-4 flex items-center gap-3">
                                <div class="w-10 h-10 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 text-white flex items-center justify-center font-bold text-sm shadow">
                                    {{ inf[1][0] }}
                                </div>
                                <div>
                                    <div class="font-bold text-slate-900 flex items-center gap-1.5">
                                        {{ inf[1] }} <span class="text-xs text-indigo-600">✔</span>
                                    </div>
                                    <div class="text-slate-400 text-xs">{{ inf[2] }}</div>
                                </div>
                            </td>
                            <td class="p-4 text-slate-700 font-medium">{{ inf[3] }}</td>
                            <td class="p-4 text-slate-600">{{ inf[4] }}</td>
                            <td class="p-4">
                                <span class="px-3 py-1 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700">{{ inf[5] }}</span>
                            </td>
                            <td class="p-4 font-bold text-slate-800">{{ "{:,}".format(inf[6]) if inf[6] else '—' }}</td>
                            <td class="p-4 text-rose-500 font-medium text-xs">{{ inf[7] or 'No email' }}</td>
                            <td class="p-4 text-right">
                                <a href="/delete/{{ inf[0] }}" class="text-red-500 hover:text-red-700 text-xs font-semibold px-2.5 py-1 rounded bg-red-50 hover:bg-red-100">ডিলিট</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="7" class="p-12 text-center text-slate-400">
                                <div class="text-4xl mb-2">🔍</div>
                                <div class="font-medium text-slate-600">কোনো ইনফ্লুয়েন্সার পাওয়া যায়নি।</div>
                                <p class="text-xs text-slate-400 mt-1">উপরের ফিল্টার রিসেট করুন অথবা নতুন ইনফ্লুয়েন্সার যোগ করুন।</p>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>

        </main>
    </div>

    <!-- Lucide Icons Script -->
    <script>
        lucide.createIcons();
    </script>
</body>
</html>
"""

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS influencers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            handle TEXT,
            category TEXT,
            location TEXT,
            platform TEXT,
            followers INTEGER,
            email TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.route('/')
def index():
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    location = request.args.get('location', '').strip()
    platform = request.args.get('platform', '').strip()
    min_followers = request.args.get('min_followers', '').strip()

    sql = "SELECT id, name, handle, category, location, platform, followers, email, created_at FROM influencers WHERE 1=1"
    params = []

    if q:
        sql += " AND (name LIKE ? OR handle LIKE ? OR category LIKE ? OR location LIKE ?)"
        like_q = f"%{q}%"
        params.extend([like_q, like_q, like_q, like_q])

    if category:
        sql += " AND category LIKE ?"
        params.append(f"%{category}%")

    if location:
        sql += " AND location LIKE ?"
        params.append(f"%{location}%")

    if platform:
        sql += " AND platform = ?"
        params.append(platform)

    if min_followers.isdigit():
        sql += " AND followers >= ?"
        params.append(int(min_followers))

    sql += " ORDER BY id DESC"

    conn = sqlite3.connect(DB_PATH)
    influencers = conn.execute(sql, params).fetchall()
    conn.close()

    return render_template_string(
        HTML,
        influencers=influencers,
        query=q,
        sel_category=category,
        sel_location=location,
        sel_platform=platform,
        min_followers=min_followers
    )

@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    handle = request.form['handle']
    category = request.form['category']
    location = request.form['location']
    platform = request.form['platform']
    followers_str = request.form['followers']
    followers = int(followers_str) if followers_str.isdigit() else 0
    email = request.form['email'] or 'No email'
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT INTO influencers (name, handle, category, location, platform, followers, email, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, handle, category, location, platform, followers, email, created_at))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM influencers WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
