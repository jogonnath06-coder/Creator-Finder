from flask import Flask, render_template_string, request, redirect, url_for
from datetime import datetime
import os
import sqlite3

# Neon (PostgreSQL) support
try:
    import psycopg2
    import psycopg2.extras
    HAS_POSTGRES = True
except ImportError:
    HAS_POSTGRES = False

app = Flask(__name__)
app.secret_key = os.environ.get("INFL_SECRET_KEY", "ultra-secret-modash-key")

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    if DATABASE_URL and HAS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

def init_db():
    if not (DATABASE_URL and HAS_POSTGRES):
        conn = sqlite3.connect("influencers.db")
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS influencers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                handle TEXT,
                location TEXT,
                followers INTEGER,
                created_at TEXT
            )
        """)
        conn.commit()
        cur.close()
        conn.close()

# High-Fidelity Professional SaaS UI Template
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Creator Discovery - Pro Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: #e2e8f0; border-radius: 10px; }
        ::-webkit-scrollbar-thumb:hover { background: #cbd5e1; }
    </style>
</head>
<body class="bg-[#F8FAFC] text-slate-900 flex h-screen overflow-hidden text-sm">

    <!-- Sidebar / Filter Panel -->
    <aside class="w-80 bg-white border-r border-slate-200 flex flex-col h-full z-20 shadow-[4px_0_24px_rgba(0,0,0,0.02)]">
        <!-- Logo Area -->
        <div class="p-6 border-b border-slate-50 flex items-center gap-3">
            <div class="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center text-white shadow-lg shadow-indigo-200">
                <i data-lucide="zap" class="w-5 h-5 fill-current"></i>
            </div>
            <span class="font-bold text-lg tracking-tight text-slate-800">Discovery</span>
        </div>

        <!-- Navigation Tabs -->
        <div class="px-4 py-3 flex gap-4 text-[11px] font-bold text-slate-400 uppercase tracking-widest border-b border-slate-50">
            <span class="text-indigo-600 border-b-2 border-indigo-600 pb-2 cursor-pointer">Search</span>
            <span class="hover:text-slate-600 cursor-pointer pb-2 transition">AI Search</span>
            <span class="hover:text-slate-600 cursor-pointer pb-2 transition">Collections</span>
        </div>

        <!-- Scrollable Filters -->
        <div class="flex-1 overflow-y-auto px-6 py-6 space-y-8">
            <form method="GET" action="/" id="filterForm">
                <!-- Search -->
                <div class="space-y-2">
                    <label class="text-[11px] font-bold text-slate-400 uppercase tracking-widest">General</label>
                    <div class="relative group">
                        <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-slate-400 group-focus-within:text-indigo-500 transition-colors">
                            <i data-lucide="search" class="w-4 h-4"></i>
                        </span>
                        <input type="text" name="q" value="{{ query }}" placeholder="@creator or keyword"
                               class="w-full pl-10 pr-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all">
                    </div>
                </div>

                <!-- Demographics -->
                <div class="space-y-4">
                    <label class="text-[11px] font-bold text-slate-400 uppercase tracking-widest">Demographics</label>
                    <div class="space-y-3">
                        <div class="space-y-1.5">
                            <span class="text-xs font-semibold text-slate-600 flex items-center gap-2">
                                <i data-lucide="map-pin" class="w-3.5 h-3.5 text-slate-400"></i> Location
                            </span>
                            <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. US, UK, Dhaka"
                                   class="w-full px-4 py-2 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-indigo-400 transition-all">
                        </div>
                    </div>
                </div>

                <!-- Performance -->
                <div class="space-y-4">
                    <label class="text-[11px] font-bold text-slate-400 uppercase tracking-widest">Performance</label>
                    <div class="space-y-1.5">
                        <span class="text-xs font-semibold text-slate-600 flex items-center gap-2">
                            <i data-lucide="users" class="w-3.5 h-3.5 text-slate-400"></i> Min Subscribers
                        </span>
                        <input type="number" name="min_sub" value="{{ min_sub }}" placeholder="e.g. 10000"
                               class="w-full px-4 py-2 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-indigo-400 transition-all">
                    </div>
                </div>

                <!-- Apply Buttons -->
                <div class="pt-6 flex gap-3">
                    <a href="/" class="px-4 py-2.5 rounded-xl border border-slate-200 text-slate-600 font-semibold hover:bg-slate-50 transition-all text-center flex-1">Reset</a>
                    <button type="submit" class="px-4 py-2.5 rounded-xl bg-indigo-600 text-white font-semibold hover:bg-indigo-700 shadow-lg shadow-indigo-100 transition-all flex-1">Apply</button>
                </div>
            </form>
        </div>
    </aside>

    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden">
        <!-- Top Bar -->
        <header class="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8 z-10 shrink-0">
            <div class="flex items-center gap-3">
                <span class="bg-indigo-50 text-indigo-700 px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider border border-indigo-100">Live Workspace</span>
                <div class="h-4 w-px bg-slate-200 mx-1"></div>
                <p class="text-slate-500 font-medium">Neon DB: <span class="text-slate-900 font-semibold">youtube_pro_leads</span></p>
            </div>
            <div class="flex items-center gap-6">
                <div class="flex items-center gap-2 text-slate-500 hover:text-slate-800 cursor-pointer transition">
                    <i data-lucide="bell" class="w-5 h-5"></i>
                </div>
                <div class="flex items-center gap-3 pl-6 border-l border-slate-100">
                    <div class="text-right">
                        <p class="text-xs font-bold text-slate-900 leading-none">Jogonnath M</p>
                        <p class="text-[10px] font-medium text-slate-400 mt-1 uppercase">Pro Admin</p>
                    </div>
                    <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-rose-500 shadow-md border-2 border-white"></div>
                </div>
            </div>
        </header>

        <!-- Stats Bar -->
        <div class="px-8 py-4 bg-white border-b border-slate-100 flex items-center justify-between shrink-0">
            <div class="flex items-center gap-2">
                <span class="text-xl font-bold text-slate-900">{{ influencers|length }}</span>
                <span class="text-slate-400 font-medium">Results found</span>
            </div>
            <div class="flex gap-4">
                <button class="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 transition text-xs font-semibold text-slate-600">
                    <i data-lucide="download" class="w-3.5 h-3.5"></i> Export CSV
                </button>
                <div class="h-8 w-px bg-slate-100"></div>
                <select class="bg-transparent text-xs font-bold text-slate-600 focus:outline-none cursor-pointer">
                    <option>Sort by: Subscribers</option>
                    <option>Sort by: Engagement</option>
                </select>
            </div>
        </div>

        <!-- Table Container -->
        <div class="flex-1 overflow-y-auto px-8 py-6">
            <div class="bg-white rounded-2xl border border-slate-200 shadow-[0_8px_30px_rgb(0,0,0,0.02)] overflow-hidden">
                <table class="w-full text-left border-collapse">
                    <thead class="bg-slate-50/50 border-b border-slate-200 text-slate-400 font-bold uppercase tracking-widest text-[10px] sticky top-0 z-10 backdrop-blur-md">
                        <tr>
                            <th class="px-6 py-4">Creator / Channel</th>
                            <th class="px-6 py-4">Subscribers</th>
                            <th class="px-6 py-4 text-center">Avg Views</th>
                            <th class="px-6 py-4 text-center">Engagement</th>
                            <th class="px-6 py-4">Country</th>
                            <th class="px-6 py-4 text-right">Action</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {% for inf in influencers %}
                        <tr class="hover:bg-slate-50/60 transition group cursor-default">
                            <td class="px-6 py-4 flex items-center gap-4">
                                <div class="w-12 h-12 rounded-2xl bg-gradient-to-tr from-indigo-500 via-purple-500 to-rose-400 text-white flex items-center justify-center font-bold text-xl shadow-lg shadow-indigo-100 border-2 border-white ring-1 ring-slate-100">
                                    {{ inf[1][0] if inf[1] else 'Y' }}
                                </div>
                                <div class="space-y-0.5">
                                    <div class="font-bold text-slate-900 group-hover:text-indigo-600 transition flex items-center gap-1.5">
                                        {{ inf[1] }}
                                        <div class="w-3.5 h-3.5 bg-sky-400 text-white rounded-full flex items-center justify-center shadow-sm">
                                            <i data-lucide="check" class="w-2.5 h-2.5"></i>
                                        </div>
                                    </div>
                                    <div class="text-slate-400 font-medium text-[11px]">{{ inf[2] }}</div>
                                </div>
                            </td>
                            <td class="px-6 py-4">
                                <div class="font-bold text-slate-900 text-base tracking-tight">{{ "{:,}".format(inf[4]) if inf[4] else '0' }}</div>
                                <div class="text-[10px] font-bold text-emerald-500 uppercase tracking-tighter mt-0.5">+2.4% Growth</div>
                            </td>
                            <td class="px-6 py-4 text-center">
                                <div class="font-semibold text-slate-700">{{ "{:,}".format(inf[6]) if inf[6] else '—' }}</div>
                                <div class="text-[10px] text-slate-400 font-medium">Per video</div>
                            </td>
                            <td class="px-6 py-4 text-center">
                                <span class="px-2.5 py-1 rounded-lg bg-rose-50 text-rose-600 font-bold text-[11px]">4.2%</span>
                            </td>
                            <td class="px-6 py-4">
                                <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-100 text-slate-700 font-bold text-[10px] uppercase border border-slate-200">
                                    <i data-lucide="globe" class="w-3 h-3"></i> {{ inf[3] or 'N/A' }}
                                </span>
                            </td>
                            <td class="px-6 py-4 text-right">
                                <button class="px-4 py-1.5 rounded-lg bg-slate-900 text-white font-bold text-[11px] hover:bg-indigo-600 transition-all shadow-sm">View Full Profile</button>
                            </td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="6" class="py-32 text-center">
                                <div class="w-20 h-20 bg-slate-100 rounded-3xl flex items-center justify-center mx-auto mb-6 text-slate-300">
                                    <i data-lucide="search-x" class="w-10 h-10"></i>
                                </div>
                                <h3 class="text-xl font-bold text-slate-800">No creators matched</h3>
                                <p class="text-slate-400 mt-2 max-w-xs mx-auto">We couldn't find any creators matching your current filters. Try adjusting your search criteria.</p>
                                <button onclick="window.location.href='/'" class="mt-6 px-6 py-2.5 bg-indigo-600 text-white font-bold rounded-xl shadow-lg shadow-indigo-100 hover:scale-105 transition-transform">Clear all filters</button>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <!-- Lucide Icons Script -->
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
    min_sub = request.args.get('min_sub', '').strip()

    conn = get_connection()

    if DATABASE_URL and HAS_POSTGRES:
        cur = conn.cursor()
        sql = "SELECT channel_id, channel_name, username_handle, country, subscribers, total_views, avg_views, description FROM youtube_pro_leads_ordered_4 WHERE 1=1"
        params = []
        if q:
            sql += " AND (channel_name ILIKE %s OR username_handle ILIKE %s)"
            params.extend([f"%{q}%", f"%{q}%"])
        if location:
            sql += " AND country ILIKE %s"
            params.append(f"%{location}%")
        if min_sub.isdigit():
            sql += " AND subscribers >= %s"
            params.append(int(min_sub))
        sql += " ORDER BY subscribers DESC LIMIT 250"
        try:
            cur.execute(sql, params)
            rows = cur.fetchall()
            influencers = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows]
        except Exception as e:
            print(f"Postgres Error: {e}")
            influencers = []
        finally:
            cur.close()
    else:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        sql = "SELECT id, name, handle, location, followers, 0, 0, 'Local' FROM influencers WHERE 1=1"
        params = []
        if q:
            sql += " AND (name LIKE ? OR handle LIKE ?)"
            params.extend([f"%{q}%", f"%{q}%"])
        if location:
            sql += " AND location LIKE ?"
            params.append(f"%{location}%")
        if min_sub.isdigit():
            sql += " AND followers >= ?"
            params.append(int(min_sub))
        cur.execute(sql, params)
        rows = cur.fetchall()
        influencers = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows]
        cur.close()

    conn.close()
    return render_template_string(HTML, influencers=influencers, query=q, sel_location=location, min_sub=min_sub)

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
