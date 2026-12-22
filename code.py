from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get("INFL_SECRET_KEY", "dev-secret-change-me")
DB_PATH = "influencers.db"

# Neon DB support check
try:
    import psycopg2
    import psycopg2.extras
    HAS_POSTGRES = True
except ImportError:
    HAS_POSTGRES = False

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    if DATABASE_URL and HAS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

# আধুনিক ড্যাশবোর্ড UI
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Discovery - Advanced Search</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
</head>
<body class="bg-slate-50 text-slate-800 font-sans flex h-screen">

    <!-- Sidebar Filter Panel -->
    <aside class="w-80 bg-white border-r border-slate-200 p-6 overflow-y-auto">
        <h2 class="text-lg font-bold mb-6">Search filters</h2>
        <form method="GET" action="/">
            <!-- Demographics -->
            <div class="mb-6">
                <h3 class="text-xs font-bold text-slate-400 uppercase mb-3">Demographics</h3>
                <input type="text" name="location" value="{{ sel_location }}" placeholder="Location (e.g. US)" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm mb-2">
            </div>
            <!-- Performance -->
            <div class="mb-6">
                <h3 class="text-xs font-bold text-slate-400 uppercase mb-3">Performance</h3>
                <div class="grid grid-cols-2 gap-2">
                    <input type="number" name="min_followers" value="{{ min_followers }}" placeholder="Min Followers" class="border border-slate-200 rounded-lg px-3 py-2 text-sm">
                    <input type="text" name="min_engagement" value="{{ min_engagement }}" placeholder="Min Engagement %" class="border border-slate-200 rounded-lg px-3 py-2 text-sm">
                </div>
            </div>
            <!-- Content -->
            <div class="mb-6">
                <h3 class="text-xs font-bold text-slate-400 uppercase mb-3">Content</h3>
                <input type="text" name="q" value="{{ query }}" placeholder="Keywords (e.g. cooking)" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm">
            </div>
            <button type="submit" class="w-full bg-indigo-600 text-white font-semibold py-2 rounded-lg hover:bg-indigo-700">Search</button>
        </form>
    </aside>

    <!-- Results Table -->
    <main class="flex-1 overflow-y-auto p-8">
        <h2 class="text-2xl font-bold mb-6">207 profiles</h2>
        <div class="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
            <table class="w-full text-sm">
                <thead class="bg-slate-50 border-b">
                    <tr>
                        <th class="p-4">Creator</th>
                        <th class="p-4">Followers</th>
                        <th class="p-4">Engagement</th>
                        <th class="p-4">Account Type</th>
                    </tr>
                </thead>
                <tbody class="divide-y">
                    {% for inf in influencers %}
                    <tr class="hover:bg-slate-50">
                        <td class="p-4 font-semibold">{{ inf[1] }}<br><span class="text-xs text-slate-400">{{ inf[2] }}</span></td>
                        <td class="p-4">{{ inf[4] }}</td>
                        <td class="p-4">{{ inf[6] }}</td>
                        <td class="p-4">{{ inf[8] }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </main>
</body>
</html>
"""

@app.route('/')
def index():
    q = request.args.get('q', '')
    location = request.args.get('location', '')
    min_followers = request.args.get('min_followers', '')
    min_engagement = request.args.get('min_engagement', '')

    conn = get_connection()
    if DATABASE_URL and HAS_POSTGRES:
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        # Table column mapping updated
        sql = "SELECT id, channel_name, username_handle, country, subscribers, total_views, avg_views, description FROM youtube_pro_leads_ordered_4 WHERE 1=1"
        params = []
        if q:
            sql += " AND channel_name ILIKE %s"
            params.append(f"%{q}%")
        if location:
            sql += " AND country ILIKE %s"
            params.append(f"%{location}%")
    else:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        sql = "SELECT id, name, handle, location, followers, 0, 0, 'Local' FROM influencers WHERE 1=1"
        params = []
        if q:
            sql += " AND name LIKE ?"
            params.append(f"%{q}%")
    
    cur.execute(sql, params)
    influencers = cur.fetchall()
    conn.close()
    
    return render_template_string(HTML, influencers=influencers, query=q, sel_location=location, min_followers=min_followers, min_engagement=min_engagement)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
