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

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    """Neon (PostgreSQL) অথবা লোকাল SQLite কানেকশন রিটার্ন করে"""
    if DATABASE_URL and HAS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

def init_db():
    """লোকাল SQLite এর জন্য টেবিল তৈরি করে (Neon এ অলরেডি টেবিল রয়েছে)"""
    if not (DATABASE_URL and HAS_POSTGRES):
        conn = sqlite3.connect("influencers.db")
        cur = conn.cursor()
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

# HTML Template (Discovery SaaS UI matching Neon table schema)
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Discovery - Influencer Finder Pro (Neon DB Connected)</title>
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
                <h1 class="text-xl font-bold text-slate-900 tracking-tight">Discovery (Neon DB: youtube_pro_leads)</h1>
                <span class="text-xs bg-emerald-50 text-emerald-700 px-2.5 py-0.5 rounded-full font-semibold border border-emerald-100">Live DB Connected</span>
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
                            <input type="text" name="q" value="{{ query }}" placeholder="Search by channel name or username..." class="w-full pl-10 pr-24 py-3 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium focus:outline-none focus:ring-2 focus:ring-indigo-500">
                            <button type="submit" class="absolute right-2 top-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold px-4 py-1.5 rounded-lg transition">Filter</button>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Country / Location</label>
                            <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. US" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                        </div>
                        <div>
                            <label class="block text-[11px] font-semibold text-slate-500 mb-1">Min Subscribers</label>
                            <input type="number" name="min_subscribers" value="{{ min_subscribers }}" placeholder="e.g. 10000" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                        </div>
                        <div class="flex items-end gap-2">
                            <a href="/" class="bg-slate-100 hover:bg-slate-200 text-slate-600 font-semibold px-4 py-2.5 rounded-xl text-xs transition text-center flex-1">Reset</a>
                            <button type="submit" class="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold px-6 py-2.5 rounded-xl text-xs shadow-sm transition flex-1">
                                Search Leads
                            </button>
                        </div>
                    </div>
                </form>
            </div>

            <!-- Results Table -->
            <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden mb-12">
                <div class="p-4 border-b border-slate-200 text-sm font-semibold text-slate-700">
                    ফলাফল: <span class="text-indigo-600 font-bold">{{ influencers|length }} জন</span> ক্রিয়েটর পাওয়া গেছে (Neon DB থেকে লোড হয়েছে)
                </div>
                <table class="w-full text-sm text-left border-collapse">
                    <thead class="bg-slate-50/80 border-b border-slate-200 text-slate-500 text-xs uppercase tracking-wider">
                        <tr>
                            <th class="p-4 font-semibold">Channel / Creator</th>
                            <th class="p-4 font-semibold">Country</th>
                            <th class="p-4 font-semibold">Subscribers</th>
                            <th class="p-4 font-semibold">Total Views</th>
                            <th class="p-4 font-semibold">Avg Views</th>
                            <th class="p-4 font-semibold">Description</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {% for inf in influencers %}
                        <tr class="hover:bg-slate-50/80 transition">
                            <td class="p-4 flex items-center gap-3">
                                <div class="w-10 h-10 rounded-full bg-gradient-to-tr from-red-500 to-indigo-600 text-white flex items-center justify-center font-bold text-sm shadow">
                                    {{ inf[1][0] if inf[1] else 'Y' }}
                                </div>
                                <div>
                                    <div class="font-bold text-slate-900 flex items-center gap-1.5">
                                        {{ inf[1] }} <span class="text-xs text-indigo-600">✔</span>
                                    </div>
                                    <div class="text-slate-400 text-xs">{{ inf[2] }}</div>
                                </div>
                            </td>
                            <td class="p-4 text-slate-700 font-medium">{{ inf[3] }}</td>
                            <td class="p-4 font-bold text-slate-800">{{ "{:,}".format(inf[4]) if inf[4] else '—' }}</td>
                            <td class="p-4 text-slate-600">{{ "{:,}".format(inf[5]) if inf[5] else '—' }}</td>
                            <td class="p-4 text-slate-600">{{ "{:,}".format(inf[6]) if inf[6] else '—' }}</td>
                            <td class="p-4 text-slate-500 text-xs truncate max-w-xs">{{ inf[7] or '—' }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="6" class="p-12 text-center text-slate-400">
                                <div class="text-4xl mb-2">🔍</div>
                                <div class="font-medium text-slate-600">কোনো ক্রিয়েটর পাওয়া যায়নি।</div>
                                <p class="text-xs text-slate-400 mt-1">ফিল্টার রিসেট করে আবার চেষ্টা করুন।</p>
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
    location = request.args.get('location', '').strip()
    min_subscribers = request.args.get('min_subscribers', '').strip()

    conn = get_connection()
    if DATABASE_URL and HAS_POSTGRES:
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        # Neon database table from user screenshot: youtube_pro_leads_ordered_4
        sql = "SELECT id, channel_name, username_handle, country, subscribers, total_views, avg_views, description FROM youtube_pro_leads_ordered_4 WHERE 1=1"
        params = []
        ph = "%s"

        if q:
            sql += f" AND (channel_name LIKE {ph} OR username_handle LIKE {ph})"
            like_q = f"%{q}%"
            params.extend([like_q, like_q])

        if location:
            sql += f" AND country LIKE {ph}"
            params.append(f"%{location}%")

        if min_subscribers.isdigit():
            sql += f" AND subscribers >= {ph}"
            params.append(int(min_subscribers))

        sql += " ORDER BY subscribers DESC LIMIT 100"
    else:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        sql = "SELECT id, name, handle, location, followers AS subscribers, 0 AS total_views, 0 AS avg_views, 'Local DB Lead' AS description FROM influencers WHERE 1=1"
        params = []
        ph = "?"

        if q:
            sql += f" AND (name LIKE {ph} OR handle LIKE {ph})"
            like_q = f"%{q}%"
            params.extend([like_q, like_q])

        if location:
            sql += f" AND location LIKE {ph}"
            params.append(f"%{location}%")

        if min_subscribers.isdigit():
            sql += f" AND followers >= {ph}"
            params.append(int(min_subscribers))

        sql += " ORDER BY id DESC LIMIT 100"

    cur.execute(sql, params)
    rows = cur.fetchall()

    influencers = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows]

    cur.close()
    conn.close()

    return render_template_string(
        HTML,
        influencers=influencers,
        query=q,
        sel_location=location,
        min_subscribers=min_subscribers
    )

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
