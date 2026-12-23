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
app.secret_key = os.environ.get("INFL_SECRET_KEY", "pro-discovery-v3-key")

# DATABASE_URL ঠিক করা (postgres:// -> postgresql://)
DATABASE_URL = os.environ.get("DATABASE_URL")
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

def get_connection():
    if DATABASE_URL and HAS_POSTGRES:
        # SSL Mode অপরিহার্য Neon এর জন্য
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

def get_all_tables():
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
    except Exception as e:
        print(f"Table Fetch Error: {e}")
        return []

def get_table_columns(table_name):
    conn = get_connection()
    cur = conn.cursor()
    try:
        if DATABASE_URL and HAS_POSTGRES:
            cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{table_name}'")
        else:
            cur.execute(f"PRAGMA table_info({table_name})")
            return [col[1] for col in cur.fetchall()]
        return [row[0] for row in cur.fetchall()]
    except:
        return []
    finally:
        cur.close()
        conn.close()

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Neon Discovery Pro</title>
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
            <span class="font-bold text-base text-slate-800 tracking-tight">Neon Discovery</span>
        </div>

        <div class="flex-1 overflow-y-auto p-6 space-y-6">
            <form method="GET" action="/">
                <div class="space-y-4">
                    <div>
                        <label class="text-[10px] font-bold text-indigo-600 uppercase tracking-widest block mb-2">Select Lead Source</label>
                        <select name="table" onchange="this.form.submit()" class="w-full px-3 py-2.5 bg-indigo-50/50 border border-indigo-100 rounded-xl font-bold text-indigo-900 outline-none">
                            {% for t in all_tables %}
                            <option value="{{ t }}" {% if t == selected_table %}selected{% endif %}>{{ t }}</option>
                            {% endfor %}
                        </select>
                    </div>

                    <div class="h-px bg-slate-100 my-2"></div>

                    <div>
                        <label class="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-2">Search</label>
                        <input type="text" name="q" value="{{ query }}" placeholder="Name, handle..." class="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:border-indigo-500">
                    </div>

                    <div>
                        <label class="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-2">Country</label>
                        <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. US, IN" class="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:border-indigo-500">
                    </div>

                    <button type="submit" class="w-full py-2.5 bg-indigo-600 text-white font-bold rounded-xl shadow-md hover:bg-indigo-700 transition-all">Apply Filter</button>
                    <a href="/" class="block text-center text-xs text-slate-400 hover:text-indigo-600 mt-2 font-medium">Reset Filters</a>
                </div>
            </form>
        </div>

        <div class="p-4 bg-slate-50 border-t border-slate-100">
            <div class="text-[9px] font-bold text-slate-400 uppercase mb-2">Connection Status</div>
            <div class="flex items-center gap-2">
                <div class="w-2 h-2 rounded-full {% if db_type == 'PostgreSQL' %}bg-emerald-500{% else %}bg-amber-500{% endif %} animate-pulse"></div>
                <span class="text-[10px] font-bold text-slate-600">{{ db_type }} Active</span>
            </div>
        </div>
    </aside>

    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden">
        <header class="h-14 bg-white border-b border-slate-200 flex items-center justify-between px-8 shrink-0">
            <div class="flex items-center gap-3">
                <span class="bg-indigo-50 text-indigo-700 px-2.5 py-1 rounded-full text-[10px] font-extrabold uppercase border border-indigo-100 tracking-tighter">Live Explorer</span>
                <p class="text-slate-400">Current View: <span class="text-slate-900 font-bold ml-1">{{ selected_table }}</span></p>
            </div>
            <div class="w-8 h-8 rounded-xl bg-gradient-to-tr from-indigo-500 to-rose-400 shadow-sm border border-white"></div>
        </header>

        <div class="flex-1 overflow-y-auto p-8">
            {% if error_msg %}
            <div class="mb-6 p-4 bg-rose-50 border border-rose-100 rounded-2xl flex gap-3 items-center text-rose-700">
                <i data-lucide="alert-circle" class="w-5 h-5 shrink-0"></i>
                <div>
                    <p class="font-bold text-sm">Database Error</p>
                    <p class="text-xs opacity-90">{{ error_msg }}</p>
                </div>
            </div>
            {% endif %}

            <div class="flex justify-between items-center mb-6">
                <h2 class="text-xl font-bold text-slate-900">{{ influencers|length }} <span class="text-slate-400 font-normal ml-1">Results found</span></h2>
                <button class="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-bold text-slate-600"><i data-lucide="download" class="w-3.5 h-3.5"></i> Export</button>
            </div>

            <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
                <table class="w-full text-left border-collapse">
                    <thead class="bg-slate-50 border-b border-slate-200 text-slate-400 font-bold uppercase tracking-widest text-[9px]">
                        <tr>
                            <th class="px-6 py-4">Creator / Channel</th>
                            <th class="px-6 py-4 text-center">Location</th>
                            <th class="px-6 py-4 text-center">Metrics (Subs)</th>
                            <th class="px-6 py-4 text-right">Details</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {% for inf in influencers %}
                        <tr class="hover:bg-slate-50/50 transition">
                            <td class="px-6 py-5 flex items-center gap-4">
                                <div class="w-11 h-11 rounded-2xl bg-slate-100 text-indigo-600 flex items-center justify-center font-bold text-lg shadow-sm border border-white ring-1 ring-slate-100">
                                    {{ inf.name[0] if inf.name else 'Y' }}
                                </div>
                                <div class="space-y-0.5">
                                    <div class="font-bold text-slate-900 text-sm tracking-tight">{{ inf.name }}</div>
                                    <div class="text-slate-400 text-[11px] font-medium">{{ inf.handle or '@no_handle' }}</div>
                                </div>
                            </td>
                            <td class="px-6 py-5 text-center">
                                <span class="inline-flex px-2 py-0.5 rounded-lg bg-slate-100 text-slate-600 font-bold text-[10px] uppercase border border-slate-200">{{ inf.location or 'N/A' }}</span>
                            </td>
                            <td class="px-6 py-5 text-center">
                                <div class="font-extrabold text-slate-800 text-base tracking-tight">{{ inf.followers }}</div>
                            </td>
                            <td class="px-6 py-5 text-right">
                                <button class="px-3.5 py-1.5 rounded-lg bg-slate-900 text-white font-bold text-[10px] hover:bg-indigo-600 transition-all uppercase tracking-tighter">View</button>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
                {% if not influencers and not error_msg %}
                <div class="py-32 text-center">
                    <div class="w-16 h-16 bg-slate-50 rounded-full flex items-center justify-center mx-auto mb-4 text-slate-200"><i data-lucide="search-x" class="w-8 h-8"></i></div>
                    <h3 class="font-bold text-slate-800">No matching leads</h3>
                    <p class="text-slate-400 text-xs mt-1">Try switching the table or clearing your filters.</p>
                </div>
                {% endif %}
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
    if not table_name and all_tables:
        table_name = all_tables[0]

    influencers = []
    error_msg = None
    db_type = "PostgreSQL" if HAS_POSTGRES and DATABASE_URL else "SQLite (Local)"

    if table_name:
        cols = get_table_columns(table_name)
        if not cols:
            error_msg = f"Could not read columns for table '{table_name}'."
        else:
            # কলাম ম্যাপিং
            name_col = next((c for c in cols if c.lower() in ('channel_name', 'name', 'title')), 'NULL')
            handle_col = next((c for c in cols if c.lower() in ('username_handle', 'handle', 'username')), 'NULL')
            loc_col = next((c for c in cols if c.lower() in ('country', 'location')), 'NULL')
            fol_col = next((c for c in cols if c.lower() in ('subscribers', 'followers', 'subs')), '0')

            try:
                conn = get_connection()
                cur = conn.cursor()
                sql = f'SELECT "{name_col}", "{handle_col}", "{loc_col}", "{fol_col}" FROM "{table_name}" WHERE 1=1'
                params = []
                ph = "%s" if HAS_POSTGRES and DATABASE_URL else "?"

                if q:
                    sql += f" AND (CAST(\"{name_col}\" AS TEXT) ILIKE {ph} OR CAST(\"{handle_col}\" AS TEXT) ILIKE {ph})" if HAS_POSTGRES else f" AND (\"{name_col}\" LIKE {ph} OR \"{handle_col}\" LIKE {ph})"
                    params.extend([f"%{q}%", f"%{q}%"])
                if location and loc_col != 'NULL':
                    sql += f" AND CAST(\"{loc_col}\" AS TEXT) ILIKE {ph}" if HAS_POSTGRES else f" AND \"{loc_col}\" LIKE {ph}"
                    params.append(f"%{location}%")

                sql += f' ORDER BY "{fol_col}" DESC NULLS LAST LIMIT 200'
                cur.execute(sql, params)
                rows = cur.fetchall()
                for r in rows:
                    influencers.append({'name': r[0], 'handle': r[1], 'location': r[2], 'followers': f"{r[3]:,}" if isinstance(r[3], (int, float)) else r[3]})
                cur.close()
                conn.close()
            except Exception as e:
                error_msg = str(e)
                print(f"Query Error: {e}")

    return render_template_string(HTML, influencers=influencers, all_tables=all_tables, selected_table=table_name, query=q, sel_location=location, error_msg=error_msg, db_type=db_type)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
