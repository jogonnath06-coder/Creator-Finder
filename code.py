from flask import Flask, render_template_string, request, redirect, url_for
from datetime import datetime
import os
import sqlite3

# Neon (PostgreSQL) এর জন্য লাইব্রেরি ইমপোর্ট
try:
    import psycopg2
    import psycopg2.extras
    HAS_POSTGRES = True
except ImportError:
    HAS_POSTGRES = False

app = Flask(__name__)
app.secret_key = os.environ.get("INFL_SECRET_KEY", "modash-secret-key")

# Render এর Environment Variables থেকে ডাটাবেস ইউআরএল নেওয়া
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    """Neon (PostgreSQL) অথবা লোকাল SQLite কানেকশন রিটার্ন করে"""
    if DATABASE_URL and HAS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

def init_db():
    """লোকাল SQLite এর জন্য বেসিক টেবিল (যদি Neon কানেক্ট না থাকে)"""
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

# Modash-Style UI Template
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Creator Discovery - Modash Style</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
</head>
<body class="bg-slate-50 text-slate-900 font-sans flex h-screen overflow-hidden">

    <!-- Left Sidebar -->
    <aside class="w-80 bg-white border-r border-slate-200 flex flex-col h-full z-10 shadow-sm">
        <div class="p-4 border-b border-slate-100 flex items-center justify-between">
            <div class="flex gap-4 text-[10px] font-bold text-slate-400 uppercase tracking-tighter">
                <span class="hover:text-slate-800 cursor-pointer">AI Search</span>
                <span class="text-indigo-600 border-b-2 border-indigo-600 pb-1 cursor-pointer">Search</span>
                <span class="hover:text-slate-800 cursor-pointer">Brand mentions</span>
            </div>
        </div>

        <div class="p-4 border-b border-slate-100 bg-slate-50/50 flex gap-2">
            <button class="bg-white border border-slate-200 shadow-sm text-[11px] font-bold px-3 py-1.5 rounded-lg flex-1 text-center">Instagram</button>
            <button class="bg-white/50 border border-slate-200 text-slate-400 text-[11px] font-bold px-3 py-1.5 rounded-lg flex-1 text-center">TikTok</button>
            <button class="bg-indigo-600 text-white text-[11px] font-bold px-3 py-1.5 rounded-lg flex-1 text-center shadow-sm">YouTube</button>
        </div>

        <div class="flex-1 overflow-y-auto p-5 space-y-6">
            <form method="GET" action="/">
                <div class="relative mb-6">
                    <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-slate-400">🔍</span>
                    <input type="text" name="q" value="{{ query }}" placeholder="@creator or email" class="w-full pl-9 pr-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium focus:outline-none focus:ring-1 focus:ring-indigo-600">
                </div>

                <div class="space-y-4 pb-6 border-b border-slate-100">
                    <h3 class="font-bold text-slate-400 uppercase tracking-widest text-[9px]">Demographics</h3>
                    <div>
                        <label class="block text-[10px] font-bold text-slate-500 mb-1">Location</label>
                        <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. United States, US" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                    </div>
                </div>

                <div class="space-y-4 py-6 border-b border-slate-100">
                    <h3 class="font-bold text-slate-400 uppercase tracking-widest text-[9px]">Performance</h3>
                    <div>
                        <label class="block text-[10px] font-bold text-slate-500 mb-1">Min Subscribers</label>
                        <input type="number" name="min_sub" value="{{ min_sub }}" placeholder="e.g. 10000" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                    </div>
                </div>

                <div class="pt-6 flex gap-2">
                    <a href="/" class="bg-slate-100 text-slate-600 text-[11px] font-bold py-2.5 px-4 rounded-xl text-center flex-1 hover:bg-slate-200 transition">Reset</a>
                    <button type="submit" class="bg-indigo-600 text-white text-[11px] font-bold py-2.5 px-4 rounded-xl flex-1 shadow-md hover:bg-indigo-700 transition">Search</button>
                </div>
            </form>
        </div>
    </aside>

    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden bg-white">
        <div class="h-14 border-b border-slate-200 flex items-center justify-between px-8 text-[11px] text-slate-500 font-bold uppercase tracking-wider">
            <div class="flex items-center gap-2">
                <span class="text-slate-900 text-sm normal-case">{{ influencers|length }} profiles</span>
                <span class="bg-emerald-50 text-emerald-600 px-2 py-0.5 rounded-full border border-emerald-100 normal-case font-semibold">Neon DB Active</span>
            </div>
            <div class="flex items-center gap-8">
                <span class="cursor-pointer hover:text-slate-800">Followers ▼</span>
                <span class="cursor-pointer hover:text-slate-800">ER% ▼</span>
                <span class="cursor-pointer hover:text-slate-800">Engagement ▼</span>
                <span class="cursor-pointer hover:text-slate-800">Country ▼</span>
            </div>
        </div>

        <div class="flex-1 overflow-y-auto">
            <table class="w-full text-xs text-left border-collapse">
                <thead class="bg-slate-50/60 border-b border-slate-200 text-slate-400 font-bold uppercase tracking-tighter sticky top-0 z-10">
                    <tr>
                        <th class="p-5">Creator</th>
                        <th class="p-5">Subscribers</th>
                        <th class="p-5">Total Views</th>
                        <th class="p-5">Avg Views</th>
                        <th class="p-5">Country</th>
                        <th class="p-5 text-right">Action</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-100">
                    {% for inf in influencers %}
                    <tr class="hover:bg-slate-50/60 transition group">
                        <td class="p-5 flex items-center gap-4">
                            <div class="w-11 h-11 rounded-full bg-gradient-to-tr from-indigo-500 to-rose-400 text-white flex items-center justify-center font-bold text-lg shadow-sm">
                                {{ inf[1][0] if inf[1] else 'Y' }}
                            </div>
                            <div>
                                <div class="font-bold text-slate-900 text-sm flex items-center gap-1.5">
                                    {{ inf[1] }} <span class="text-indigo-600 text-[10px] bg-indigo-50 px-1 rounded">✔</span>
                                </div>
                                <div class="text-slate-400 font-medium">{{ inf[2] }}</div>
                            </div>
                        </td>
                        <td class="p-5 font-extrabold text-slate-800">{{ "{:,}".format(inf[4]) if inf[4] else '0' }}</td>
                        <td class="p-5 text-slate-600 font-medium">{{ "{:,}".format(inf[5]) if inf[5] else '—' }}</td>
                        <td class="p-5 text-slate-600 font-medium">{{ "{:,}".format(inf[6]) if inf[6] else '—' }}</td>
                        <td class="p-5">
                            <span class="bg-slate-100 text-slate-700 px-2 py-1 rounded text-[10px] font-bold uppercase">{{ inf[3] or 'N/A' }}</span>
                        </td>
                        <td class="p-5 text-right">
                            <span class="text-indigo-600 hover:text-indigo-800 font-bold cursor-pointer group-hover:underline">View profile</span>
                        </td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="6" class="p-20 text-center">
                            <div class="w-16 h-16 bg-slate-100 rounded-full flex items-center justify-center mx-auto mb-4 text-slate-300 text-2xl">🔍</div>
                            <div class="font-bold text-slate-800">No results found</div>
                            <p class="text-slate-400 text-[11px] mt-1">Try clearing filters or checking your database connection.</p>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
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
    min_sub = request.args.get('min_sub', '').strip()

    conn = get_connection()

    # Neon PostgreSQL logic
    if DATABASE_URL and HAS_POSTGRES:
        cur = conn.cursor()
        # Table: youtube_pro_leads_ordered_4
        # Columns: channel_id, channel_name, username_handle, country, subscribers, total_views, avg_views, description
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

        sql += " ORDER BY subscribers DESC LIMIT 200"

        try:
            cur.execute(sql, params)
            rows = cur.fetchall()
            # PostgreSQL returns standard tuples
            influencers = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows]
        except Exception as e:
            print(f"Postgres Error: {e}")
            influencers = []
        finally:
            cur.close()

    # Local SQLite logic (Fallback)
    else:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        sql = "SELECT id, name, handle, location, followers AS subscribers, 0, 0, 'Local' FROM influencers WHERE 1=1"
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

    return render_template_string(
        HTML,
        influencers=influencers,
        query=q,
        sel_location=location,
        min_sub=min_sub
    )

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
