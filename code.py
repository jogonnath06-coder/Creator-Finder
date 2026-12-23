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
app.secret_key = os.environ.get("INFL_SECRET_KEY", "pro-discovery-key-99")

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    if DATABASE_URL and HAS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

def get_all_tables():
    """ডাটাবেসের সব পাবলিক টেবিল খুঁজে বের করে"""
    try:
        conn = get_connection()
        cur = conn.cursor()
        if DATABASE_URL and HAS_POSTGRES:
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE' ORDER BY table_name")
        else:
            cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cur.fetchall() if row[0] not in ('spatial_ref_sys', 'influencers')]
        cur.close()
        conn.close()
        return tables
    except:
        return []

def get_table_columns(table_name):
    """একটি টেবিলের সব কলামের নাম নিয়ে আসে"""
    conn = get_connection()
    cur = conn.cursor()
    columns = []
    try:
        if DATABASE_URL and HAS_POSTGRES:
            cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{table_name}'")
        else:
            cur.execute(f"PRAGMA table_info({table_name})")
            return [col[1] for col in cur.fetchall()]
        columns = [row[0] for row in cur.fetchall()]
    except:
        pass
    finally:
        cur.close()
        conn.close()
    return columns

# Ultra-Flexible UI Template
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Neon Multi-Table Discovery</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <style>body { font-family: 'Inter', sans-serif; }</style>
</head>
<body class="bg-[#F9FAFB] text-slate-900 flex h-screen overflow-hidden text-sm">

    <!-- Sidebar -->
    <aside class="w-72 bg-white border-r border-slate-200 flex flex-col h-full shadow-sm">
        <div class="p-6 border-b border-slate-50 flex items-center gap-3">
            <div class="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center text-white shadow-lg"><i data-lucide="database" class="w-4 h-4"></i></div>
            <span class="font-bold text-base text-slate-800">Neon Discovery</span>
        </div>

        <div class="flex-1 overflow-y-auto p-6 space-y-6">
            <form method="GET" action="/">
                <div class="space-y-4">
                    <div>
                        <label class="text-[10px] font-bold text-indigo-600 uppercase tracking-widest block mb-2">Active Table</label>
                        <select name="table" onchange="this.form.submit()" class="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl font-semibold text-slate-700 focus:ring-2 focus:ring-indigo-500/20 outline-none transition-all">
                            {% for t in all_tables %}
                            <option value="{{ t }}" {% if t == selected_table %}selected{% endif %}>{{ t }}</option>
                            {% endfor %}
                        </select>
                    </div>

                    <div class="h-px bg-slate-100 my-4"></div>

                    <div>
                        <label class="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-2">Global Search</label>
                        <div class="relative">
                            <i data-lucide="search" class="w-4 h-4 absolute left-3 top-2.5 text-slate-400"></i>
                            <input type="text" name="q" value="{{ query }}" placeholder="Name, handle..." class="w-full pl-10 pr-3 py-2 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:border-indigo-500 transition-all">
                        </div>
                    </div>

                    <div>
                        <label class="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-2">Country Filter</label>
                        <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. US, UK" class="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:border-indigo-500">
                    </div>

                    <button type="submit" class="w-full py-2.5 bg-indigo-600 text-white font-bold rounded-xl shadow-md hover:bg-indigo-700 transition-all">Apply Filter</button>
                    <a href="/" class="block text-center text-xs text-slate-400 hover:text-indigo-600 mt-2">Reset all filters</a>
                </div>
            </form>
        </div>
    </aside>

    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden">
        <header class="h-14 bg-white border-b border-slate-200 flex items-center justify-between px-8 shrink-0">
            <div class="flex items-center gap-3">
                <span class="bg-emerald-50 text-emerald-600 px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase border border-emerald-100">Live Database</span>
                <div class="h-4 w-px bg-slate-200 mx-1"></div>
                <p class="text-slate-500">Browsing: <span class="text-slate-900 font-bold">{{ selected_table }}</span></p>
            </div>
            <div class="w-8 h-8 rounded-full bg-slate-100 border border-slate-200 flex items-center justify-center font-bold text-slate-500 text-xs">J</div>
        </header>

        <div class="flex-1 overflow-y-auto p-8">
            <div class="mb-6">
                <h2 class="text-xl font-bold text-slate-900">{{ influencers|length }} <span class="text-slate-400 font-normal">Profiles found</span></h2>
            </div>

            <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
                <table class="w-full text-left border-collapse">
                    <thead class="bg-slate-50 border-b border-slate-200 text-slate-400 font-bold uppercase tracking-widest text-[9px]">
                        <tr>
                            <th class="px-6 py-4">Creator Information</th>
                            <th class="px-6 py-4">Location</th>
                            <th class="px-6 py-4">Metrics</th>
                            <th class="px-6 py-4 text-right">Details</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {% for inf in influencers %}
                        <tr class="hover:bg-slate-50/50 transition">
                            <td class="px-6 py-5 flex items-center gap-4">
                                <div class="w-10 h-10 rounded-full bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold text-base shadow-sm border border-indigo-100">
                                    {{ inf.name[0] if inf.name else '?' }}
                                </div>
                                <div>
                                    <div class="font-bold text-slate-900 text-sm">{{ inf.name }}</div>
                                    <div class="text-slate-400 text-xs">{{ inf.handle or '@no_handle' }}</div>
                                </div>
                            </td>
                            <td class="px-6 py-5">
                                <span class="px-2 py-1 rounded-md bg-slate-100 text-slate-600 font-bold text-[10px] uppercase">{{ inf.location or 'N/A' }}</span>
                            </td>
                            <td class="px-6 py-5">
                                <div class="font-bold text-slate-800 text-sm">{{ inf.followers }} <span class="text-[10px] text-slate-400 font-normal uppercase ml-0.5">Leads</span></div>
                            </td>
                            <td class="px-6 py-5 text-right">
                                <button class="px-4 py-1.5 rounded-lg bg-slate-900 text-white font-bold text-[10px] hover:bg-indigo-600 transition-all">Profile</button>
                            </td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="4" class="py-32 text-center">
                                <div class="w-16 h-16 bg-slate-50 rounded-full flex items-center justify-center mx-auto mb-4 text-slate-200"><i data-lucide="inbox" class="w-8 h-8"></i></div>
                                <h3 class="font-bold text-slate-800">No data found in this table</h3>
                                <p class="text-slate-400 text-xs mt-1">Try another table or reset filters.</p>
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
    if not table_name or table_name not in all_tables:
        table_name = all_tables[0] if all_tables else ""

    influencers = []
    if table_name:
        cols = get_table_columns(table_name)

        # স্মার্ট কলাম ম্যাপিং (টেবিলে কলামের নাম যাই হোক, সেটি খুঁজে নেবে)
        name_col = next((c for c in cols if c.lower() in ('channel_name', 'name', 'title', 'creator')), 'NULL')
        handle_col = next((c for c in cols if c.lower() in ('username_handle', 'handle', 'username', 'screen_name')), 'NULL')
        loc_col = next((c for c in cols if c.lower() in ('country', 'location', 'city')), 'NULL')
        fol_col = next((c for c in cols if c.lower() in ('subscribers', 'followers', 'subs', 'count')), '0')

        conn = get_connection()
        try:
            cur = conn.cursor()
            sql = f"SELECT {name_col}, {handle_col}, {loc_col}, {fol_col} FROM {table_name} WHERE 1=1"
            params = []

            ph = "%s" if HAS_POSTGRES and DATABASE_URL else "?"

            if q:
                sql += f" AND ({name_col}::text ILIKE {ph} OR {handle_col}::text ILIKE {ph})" if HAS_POSTGRES else f" AND ({name_col} LIKE {ph} OR {handle_col} LIKE {ph})"
                params.extend([f"%{q}%", f"%{q}%"])
            if location and loc_col != 'NULL':
                sql += f" AND {loc_col}::text ILIKE {ph}" if HAS_POSTGRES else f" AND {loc_col} LIKE {ph}"
                params.append(f"%{location}%")

            sql += f" ORDER BY {fol_col} DESC NULLS LAST LIMIT 250"
            cur.execute(sql, params)
            rows = cur.fetchall()
            for r in rows:
                influencers.append({'name': r[0], 'handle': r[1], 'location': r[2], 'followers': f"{r[3]:,}" if isinstance(r[3], int) else r[3]})
            cur.close()
        except Exception as e:
            print(f"Error: {e}")
        finally:
            conn.close()

    return render_template_string(HTML, influencers=influencers, all_tables=all_tables, selected_table=table_name, query=q, sel_location=location)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
