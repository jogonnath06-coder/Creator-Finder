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
app.secret_key = os.environ.get("INFL_SECRET_KEY", "ultra-secret-multi-table-key")

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    if DATABASE_URL and HAS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

def get_all_tables():
    """Neon ডাটাবেস থেকে সব টেবিলের লিস্ট নিয়ে আসে"""
    if not (DATABASE_URL and HAS_POSTGRES):
        return ["influencers"]

    conn = get_connection()
    cur = conn.cursor()
    # শুধুমাত্র পাবলিক স্কিমার ইউজার টেবিলগুলো নিয়ে আসা
    cur.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_type = 'BASE TABLE'
        ORDER BY table_name;
    """)
    tables = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()
    return tables

# UI Template with Table Selector
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Creator Discovery - Multi-Table Pro</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; }
    </style>
</head>
<body class="bg-[#F8FAFC] text-slate-900 flex h-screen overflow-hidden text-sm">

    <!-- Sidebar / Filter Panel -->
    <aside class="w-80 bg-white border-r border-slate-200 flex flex-col h-full z-20 shadow-[4px_0_24px_rgba(0,0,0,0.02)]">
        <div class="p-6 border-b border-slate-50 flex items-center gap-3">
            <div class="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center text-white shadow-lg shadow-indigo-200">
                <i data-lucide="database" class="w-5 h-5 fill-current"></i>
            </div>
            <span class="font-bold text-lg tracking-tight text-slate-800">Neon Discovery</span>
        </div>

        <div class="flex-1 overflow-y-auto px-6 py-6 space-y-8">
            <form method="GET" action="/" id="filterForm">

                <!-- Table Selection -->
                <div class="space-y-2">
                    <label class="text-[11px] font-bold text-indigo-600 uppercase tracking-widest">Select Data Source</label>
                    <select name="table" onchange="this.form.submit()" class="w-full px-4 py-2.5 bg-indigo-50 border border-indigo-100 rounded-xl focus:outline-none font-semibold text-indigo-900">
                        {% for t in all_tables %}
                        <option value="{{ t }}" {% if t == selected_table %}selected{% endif %}>{{ t }}</option>
                        {% endfor %}
                    </select>
                </div>

                <div class="h-px bg-slate-100"></div>

                <!-- Search -->
                <div class="space-y-2">
                    <label class="text-[11px] font-bold text-slate-400 uppercase tracking-widest">Search Creator</label>
                    <div class="relative group">
                        <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-slate-400">
                            <i data-lucide="search" class="w-4 h-4"></i>
                        </span>
                        <input type="text" name="q" value="{{ query }}" placeholder="Name or keyword..."
                               class="w-full pl-10 pr-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-indigo-500 transition-all">
                    </div>
                </div>

                <!-- Demographics -->
                <div class="space-y-4">
                    <label class="text-[11px] font-bold text-slate-400 uppercase tracking-widest">Filters</label>
                    <div class="space-y-1.5">
                        <span class="text-xs font-semibold text-slate-600 flex items-center gap-2">
                            <i data-lucide="map-pin" class="w-3.5 h-3.5 text-slate-400"></i> Location (Country)
                        </span>
                        <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. US, IN, BD"
                               class="w-full px-4 py-2 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-indigo-400 transition-all">
                    </div>
                </div>

                <button type="submit" class="w-full py-3 rounded-xl bg-indigo-600 text-white font-bold hover:bg-indigo-700 shadow-lg shadow-indigo-100 transition-all mt-4">
                    Refresh Results
                </button>
            </form>
        </div>
    </aside>

    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden">
        <header class="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8 z-10">
            <div class="flex items-center gap-3">
                <span class="bg-emerald-50 text-emerald-700 px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider border border-emerald-100">Database Connected</span>
                <p class="text-slate-500 font-medium">Active Table: <span class="text-indigo-600 font-bold underline">{{ selected_table }}</span></p>
            </div>
            <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-rose-500 shadow-md"></div>
        </header>

        <div class="px-8 py-4 bg-white border-b border-slate-100 flex items-center justify-between">
            <span class="text-xl font-bold text-slate-900">{{ influencers|length }} <span class="text-slate-400 font-medium text-base ml-1">Results found</span></span>
            <button class="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 transition text-xs font-semibold text-slate-600">
                <i data-lucide="download" class="w-3.5 h-3.5"></i> Export
            </button>
        </div>

        <div class="flex-1 overflow-y-auto px-8 py-6">
            <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
                <table class="w-full text-left border-collapse">
                    <thead class="bg-slate-50/50 border-b border-slate-200 text-slate-400 font-bold uppercase tracking-widest text-[10px] sticky top-0 z-10 backdrop-blur-md">
                        <tr>
                            <th class="px-6 py-4">Creator Info</th>
                            <th class="px-6 py-4">Performance</th>
                            <th class="px-6 py-4">Location</th>
                            <th class="px-6 py-4 text-right">Action</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {% for inf in influencers %}
                        <tr class="hover:bg-slate-50/60 transition group">
                            <td class="px-6 py-5 flex items-center gap-4">
                                <div class="w-10 h-10 rounded-xl bg-indigo-600 text-white flex items-center justify-center font-bold text-base shadow-sm">
                                    {{ inf[1][0] if inf[1] else 'Y' }}
                                </div>
                                <div>
                                    <div class="font-bold text-slate-900">{{ inf[1] }}</div>
                                    <div class="text-slate-400 font-medium text-[11px]">{{ inf[2] or '@handle' }}</div>
                                </div>
                            </td>
                            <td class="px-6 py-5">
                                <div class="font-bold text-slate-800 text-sm">{{ "{:,}".format(inf[4]) if inf[4] else '0' }} <span class="text-[10px] text-slate-400 font-normal">Subs</span></div>
                                <div class="text-[10px] text-slate-500 mt-0.5">{{ "{:,}".format(inf[5]) if inf[5] else '0' }} Total Views</div>
                            </td>
                            <td class="px-6 py-5">
                                <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-100 text-slate-700 font-bold text-[10px] uppercase border border-slate-200">
                                    {{ inf[3] or 'N/A' }}
                                </span>
                            </td>
                            <td class="px-6 py-5 text-right">
                                <button class="px-4 py-1.5 rounded-lg bg-slate-900 text-white font-bold text-[11px] hover:bg-indigo-600 transition-all shadow-sm">Full Profile</button>
                            </td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="4" class="py-32 text-center">
                                <i data-lucide="inbox" class="w-12 h-12 text-slate-200 mx-auto mb-4"></i>
                                <h3 class="text-lg font-bold text-slate-800">No data in this table</h3>
                                <p class="text-slate-400 mt-1">Try selecting a different table from the sidebar.</p>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <script>lucide.createIcons();</script>
</body>
</html>
"""

@app.route('/')
def index():
    q = request.args.get('q', '').strip()
    location = request.args.get('location', '').strip()
    table_name = request.args.get('table', '').strip()

    all_tables = get_all_tables()

    # যদি কোনো টেবিল সিলেক্ট করা না থাকে, তবে প্রথম টেবিলটি নাও
    if not table_name or table_name not in all_tables:
        table_name = all_tables[0] if all_tables else "influencers"

    conn = get_connection()
    influencers = []

    try:
        cur = conn.cursor()

        # টেবিলের কলাম চেক করা (কারণ সব টেবিলের কলাম এক নাও হতে পারে)
        # আমরা চেষ্টা করব কমন কলামগুলো ম্যাপ করার
        if DATABASE_URL and HAS_POSTGRES:
            # PostgreSQL logic
            # আমরা ধরে নিচ্ছি বেশির ভাগ টেবিলের স্ট্রাকচার youtube_pro_leads এর মতো
            # যদি কলাম না থাকে তবে NULL হিসেবে হ্যান্ডেল করবে
            sql = f"""
                SELECT
                    COALESCE(CAST(channel_id AS TEXT), '0'),
                    COALESCE(channel_name, 'No Name'),
                    COALESCE(username_handle, ''),
                    COALESCE(country, 'N/A'),
                    COALESCE(subscribers, 0),
                    COALESCE(total_views, 0),
                    COALESCE(avg_views, 0),
                    ''
                FROM {table_name}
                WHERE 1=1
            """
            params = []
            if q:
                sql += " AND (channel_name ILIKE %s OR username_handle ILIKE %s)"
                params.extend([f"%{q}%", f"%{q}%"])
            if location:
                sql += " AND country ILIKE %s"
                params.append(f"%{location}%")

            sql += " ORDER BY subscribers DESC LIMIT 200"
            cur.execute(sql, params)
            rows = cur.fetchall()
            influencers = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows]
        else:
            # Local SQLite logic
            cur.execute("SELECT id, name, handle, location, followers, 0, 0, '' FROM influencers LIMIT 100")
            rows = cur.fetchall()
            influencers = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows]

        cur.close()
    except Exception as e:
        print(f"Error fetching data: {e}")
        influencers = []
    finally:
        conn.close()

    return render_template_string(
        HTML,
        influencers=influencers,
        all_tables=all_tables,
        selected_table=table_name,
        query=q,
        sel_location=location
    )

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
