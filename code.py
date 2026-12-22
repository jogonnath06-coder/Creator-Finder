from flask import Flask, render_template_string, request, redirect, url_for
from datetime import datetime
import os
import sqlite3

try:
    import psycopg2
    import psycopg2.extras
    HAS_POSTGRES = True
except ImportError:
    HAS_POSTGRES = False

app = Flask(__name__)
app.secret_key = os.environ.get("INFL_SECRET_KEY", "dev-secret-change-me")

# Neon DB Connection URL (Render Environment Variable থেকে আসবে)
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    """Neon (PostgreSQL) অথবা লোকাল SQLite কানেকশন রিটার্ন করে"""
    if DATABASE_URL and HAS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

def init_db():
    """ডেটাবেস টেবিল তৈরি করে (PostgreSQL এবং SQLite উভয় সমর্থিত)"""
    conn = get_connection()
    cur = conn.cursor()

    if DATABASE_URL and HAS_POSTGRES:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS influencers (
                id SERIAL PRIMARY KEY,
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
    else:
        cur.execute("""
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
    cur.close()
    conn.close()

# HTML Template (Discovery SaaS UI)
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Discovery - Influencer Finder Pro (Neon DB)</title>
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
        </div>
    </aside>

    <!-- Main Content Area -->
    <div class="flex-1 flex flex-col overflow-hidden">

        <!-- Top Navigation Bar -->
        <header class="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8 z-10">
            <div class="flex items-center gap-3">
                <h1 class="text-xl font-bold text-slate-900 tracking-tight">Discovery (Neon DB Connected)</h1>
                <span class="text-xs bg-emerald-50 text-emerald-700 px-2.5 py-0.5 rounded-full font-semibold border border-emerald-100">Live DB</span>
            </div>
            <div class="flex items-center gap-4">
                <div class="bg-slate-900 text-white px-3 py-1 rounded-full text-xs font-semibold flex items-center gap-2">
                    <span>⚡</span> Neon Postgres
                </div>
                <div class="w-8 h-8 rounded-full bg-indigo-600 text-white flex items-center justify-center font-bold text-sm shadow">
                    J
                </div>
            </div>
        </header>

        <!-- Content Body -->
        <main class="flex-1 overflow-y-auto p-8 bg-slate-50">

            <!-- Discovery Filter Section -->
            <div class="bg-white rounded-2xl border border-slate-200 p-6 mb-8 shadow-sm">
                <form method="GET" action="/">
                    <div class="mb-4">
                        <div class="relative">
                            <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-400">🔍</span>
                            <input type="text" name="q" value="{{ query }}" placeholder="Keywords: fashion, design, name, handle..." class="w-full pl-10 pr-24 py-3 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium focus:outline-none focus:ring-2 focus:ring-indigo-500">
                            <button type="submit" class="absolute right-2 top-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold px-4 py-1.5 rounded-lg transition">Filter</button>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Category</label>
                            <input type="text" name="category" value="{{ sel_category }}" placeholder="e.g. Beauty" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                        </div>
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Location</label>
                            <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. New York" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                        </div>
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Platform</label>
                            <select name="platform" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                                <option value="">All Platforms</option>
                                <option value="Instagram" {% if sel_platform == 'Instagram' %}selected{% endif %}>Instagram</option>
                                <option value="YouTube" {% if sel_platform == 'YouTube' %}selected{% endif %}>YouTube</option>
                                <option value="TikTok" {% if sel_platform == 'TikTok' %}selected{% endif %}>TikTok</option>
                            </select>
                        </div>
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Min Followers</label>
                            <input type="number" name="min_followers" value="{{ min_followers }}" placeholder="e.g. 10000" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                        </div>
                    </div>

                    <div class="flex justify-end gap-3 pt-3 border-t border-slate-100">
                        <a href="/" class="bg-slate-100 hover:bg-slate-200 text-slate-600 font-semibold px-4 py-2.5 rounded-xl text-xs transition">Reset</a>
                        <button type="submit" class="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold px-6 py-2.5 rounded-xl text-xs shadow-sm transition">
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

            <!-- Results Table -->
            <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden mb-12">
                <div class="p-4 border-b border-slate-200 text-sm font-semibold text-slate-700">
                    ফলাফল: <span class="text-indigo-600 font-bold">{{ influencers|length }} জন</span> ক্রিয়েটর পাওয়া গেছে
                </div>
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
                                <p class="text-xs text-slate-400 mt-1">নতুন ইনফ্লুয়েন্সার যোগ করুন।</p>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>

        </main>
    </div>

    <script>
        lucide.createIcons();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    location = request.args.get('location', '').strip()
    platform = request.args.get('platform', '').strip()
    min_followers = request.args.get('min_followers', '').strip()

    conn = get_connection()
    if DATABASE_URL and HAS_POSTGRES:
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    else:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

    # Query builder
    sql = "SELECT id, name, handle, category, location, platform, followers, email, created_at FROM influencers WHERE 1=1"
    params = []

    # Placeholder switcher (? for sqlite, %s for postgres)
    ph = "%s" if (DATABASE_URL and HAS_POSTGRES) else "?"

    if q:
        sql += f" AND (name LIKE {ph} OR handle LIKE {ph} OR category LIKE {ph} OR location LIKE {ph})"
        like_q = f"%{q}%"
        params.extend([like_q, like_q, like_q, like_q])

    if category:
        sql += f" AND category LIKE {ph}"
        params.append(f"%{category}%")

    if location:
        sql += f" AND location LIKE {ph}"
        params.append(f"%{location}%")

    if platform:
        sql += f" AND platform = {ph}"
        params.append(platform)

    if min_followers.isdigit():
        sql += f" AND followers >= {ph}"
        params.append(int(min_followers))

    sql += " ORDER BY id DESC"

    cur.execute(sql, params)
    rows = cur.fetchall()

    # Convert rows to standard tuples for template iteration
    influencers = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8]] for r in rows]

    cur.close()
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

    conn = get_connection()
    cur = conn.cursor()
    ph = "%s" if (DATABASE_URL and HAS_POSTGRES) else "?"

    cur.execute(f"""
        INSERT INTO influencers (name, handle, category, location, platform, followers, email, created_at)
        VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})
    """, (name, handle, category, location, platform, followers, email, created_at))

    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete(id):
    conn = get_connection()
    cur = conn.cursor()
    ph = "%s" if (DATABASE_URL and HAS_POSTGRES) else "?"

    cur.execute(f"DELETE FROM influencers WHERE id = {ph}", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
