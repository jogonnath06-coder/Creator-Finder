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
app.secret_key = os.environ.get("INFL_SECRET_KEY", "modash-secret-key")

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    if DATABASE_URL and HAS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        return sqlite3.connect("influencers.db")

# Modash-style Professional SaaS UI Template
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Modash-Style Creator Discovery</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
</head>
<body class="bg-slate-50 text-slate-900 font-sans flex h-screen overflow-hidden">

    <!-- Left Sidebar: Modash Filters -->
    <aside class="w-80 bg-white border-r border-slate-200 flex flex-col h-full z-10">
        <!-- Top Tabs / Logo area -->
        <div class="p-4 border-b border-slate-100 flex items-center justify-between">
            <div class="flex gap-4 text-xs font-bold text-slate-400">
                <span class="hover:text-slate-800 cursor-pointer">AI Search</span>
                <span class="text-indigo-600 border-b-2 border-indigo-600 pb-1 cursor-pointer">Search</span>
                <span class="hover:text-slate-800 cursor-pointer">Brand mentions</span>
            </div>
        </div>

        <!-- Platform Toggles -->
        <div class="p-4 border-b border-slate-100 bg-slate-50/50 flex gap-2">
            <button class="bg-white border border-slate-200 shadow-sm text-xs font-semibold px-3 py-1.5 rounded-lg flex-1 text-center">Instagram</button>
            <button class="bg-white/50 border border-slate-200 text-slate-500 text-xs font-semibold px-3 py-1.5 rounded-lg flex-1 text-center">TikTok</button>
            <button class="bg-indigo-600 text-white text-xs font-semibold px-3 py-1.5 rounded-lg flex-1 text-center shadow-sm">YouTube</button>
        </div>

        <!-- Filter Scrollable Area -->
        <div class="flex-1 overflow-y-auto p-4 space-y-6 text-xs">
            <form method="GET" action="/" id="modashFilterForm">

                <!-- Search Input -->
                <div class="mb-4">
                    <div class="relative">
                        <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-slate-400">🔍</span>
                        <input type="text" name="q" value="{{ query }}" placeholder="@creator or email" class="w-full pl-9 pr-3 py-2 bg-slate-50 border border-slate-200 rounded-lg text-xs font-medium focus:outline-none focus:ring-1 focus:ring-indigo-600">
                    </div>
                </div>

                <!-- Demographics -->
                <div class="space-y-3 pb-4 border-b border-slate-100">
                    <h3 class="font-bold text-slate-400 uppercase tracking-wider text-[10px]">Demographics</h3>
                    <div>
                        <label class="block font-medium text-slate-600 mb-1">Location</label>
                        <input type="text" name="location" value="{{ sel_location }}" placeholder="e.g. United States, US" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                    </div>
                    <div>
                        <label class="block font-medium text-slate-600 mb-1">Language</label>
                        <input type="text" name="language" value="{{ sel_language }}" placeholder="e.g. English" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                    </div>
                </div>

                <!-- Performance -->
                <div class="space-y-3 py-4 border-b border-slate-100">
                    <h3 class="font-bold text-slate-400 uppercase tracking-wider text-[10px]">Performance</h3>
                    <div>
                        <label class="block font-medium text-slate-600 mb-1">Min Subscribers / Followers</label>
                        <input type="number" name="min_subscribers" value="{{ min_subscribers }}" placeholder="e.g. 10000" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                    </div>
                </div>

                <!-- Content -->
                <div class="space-y-3 py-4">
                    <h3 class="font-bold text-slate-400 uppercase tracking-wider text-[10px]">Content</h3>
                    <div>
                        <label class="block font-medium text-slate-600 mb-1">Topics / Keywords</label>
                        <input type="text" name="topic" value="{{ sel_topic }}" placeholder="e.g. cooking, tech" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-xs focus:outline-none bg-slate-50/50">
                    </div>
                </div>

                <div class="pt-4 flex gap-2">
                    <a href="/" class="bg-slate-100 text-slate-600 font-semibold py-2 px-4 rounded-lg text-center flex-1 hover:bg-slate-200">Reset</a>
                    <button type="submit" class="bg-indigo-600 text-white font-semibold py-2 px-4 rounded-lg flex-1 shadow hover:bg-indigo-700">Apply Filters</button>
                </div>
            </form>
        </div>
    </aside>

    <!-- Main Results Area -->
    <div class="flex-1 flex flex-col overflow-hidden bg-white">

        <!-- Top Bar Stats -->
        <div class="h-14 border-b border-slate-200 flex items-center justify-between px-6 text-xs text-slate-500 font-medium">
            <div class="flex items-center gap-2">
                <span class="font-bold text-slate-800 text-sm">{{ influencers|length }} profiles</span>
                <span class="bg-slate-100 px-2 py-0.5 rounded text-slate-600">YouTube DB Leads</span>
            </div>
            <div class="flex items-center gap-6">
                <span class="cursor-pointer hover:text-slate-800">Followers ▼</span>
                <span class="cursor-pointer hover:text-slate-800">ER% ▼</span>
                <span class="cursor-pointer hover:text-slate-800">Engagement ▼</span>
                <span class="cursor-pointer hover:text-slate-800">Country ▼</span>
            </div>
        </div>

        <!-- Table / Creator List -->
        <div class="flex-1 overflow-y-auto">
            <table class="w-full text-xs text-left border-collapse">
                <thead class="bg-slate-50/80 border-b border-slate-200 text-slate-400 font-semibold sticky top-0">
                    <tr>
                        <th class="p-4">Creator</th>
                        <th class="p-4">Subscribers</th>
                        <th class="p-4">Total Views</th>
                        <th class="p-4">Avg Views</th>
                        <th class="p-4">Country</th>
                        <th class="p-4 text-right">Action</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-100">
                    {% for inf in influencers %}
                    <tr class="hover:bg-slate-50/80 transition">
                        <td class="p-4 flex items-center gap-3">
                            <div class="w-10 h-10 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 text-white flex items-center justify-center font-bold text-sm shadow-sm">
                                {{ inf[1][0] if inf[1] else 'C' }}
                            </div>
                            <div>
                                <div class="font-bold text-slate-900 flex items-center gap-1">
                                    {{ inf[1] }} <span class="text-indigo-600 text-[10px]">✔</span>
                                </div>
                                <div class="text-slate-400">{{ inf[2] }}</div>
                            </div>
                        </td>
                        <td class="p-4 font-bold text-slate-800">{{ "{:,}".format(inf[4]) if inf[4] else '—' }}</td>
                        <td class="p-4 text-slate-600">{{ "{:,}".format(inf[5]) if inf[5] else '—' }}</td>
                        <td class="p-4 text-slate-600">{{ "{:,}".format(inf[6]) if inf[6] else '—' }}</td>
                        <td class="p-4 font-medium text-slate-700">{{ inf[3] or 'N/A' }}</td>
                        <td class="p-4 text-right">
                            <span class="text-indigo-600 hover:underline font-semibold cursor-pointer">View profile</span>
                        </td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="6" class="p-16 text-center text-slate-400">
                            <div class="text-4xl mb-2">🔍</div>
                            <div class="font-semibold text-slate-600 text-sm">No creators found matching your filters.</div>
                            <p class="text-xs text-slate-400 mt-1">Try resetting the filters from the left sidebar.</p>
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
    min_subscribers = request.args.get('min_subscribers', '').strip()
    topic = request.args.get('topic', '').strip()

    conn = get_connection()
    if DATABASE_URL and HAS_POSTGRES:
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        sql = "SELECT id, channel_name, username_handle, country, subscribers, total_views, avg_views, description FROM youtube_pro_leads_ordered_4 WHERE 1=1"
        params = []
        ph = "%s"

        if q:
            sql += f" AND (channel_name ILIKE {ph} OR username_handle ILIKE {ph})"
            like_q = f"%{q}%"
            params.extend([like_q, like_q])

        if location:
            sql += f" AND country ILIKE {ph}"
            params.append(f"%{location}%")

        if topic:
            sql += f" AND description ILIKE {ph}"
            params.append(f"%{topic}%")

        if min_subscribers.isdigit():
            sql += f" AND subscribers >= {ph}"
            params.append(int(min_subscribers))

        sql += " ORDER BY subscribers DESC LIMIT 150"
    else:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        sql = "SELECT id, name, handle, location, followers AS subscribers, 0, 0, 'Local' FROM influencers WHERE 1=1"
        params = []
        ph = "?"

        if q:
            sql += f" AND (name LIKE {ph} OR handle LIKE {ph})"
            like_q = f"%{q}%"
            params.extend([like_q, like_q])

        if location:
            sql += f" AND location LIKE {ph}"
            params.append(f"%{location}%")

        if topic:
            sql += f" AND notes LIKE {ph}"
            params.append(f"%{topic}%")

        if min_subscribers.isdigit():
            sql += f" AND followers >= {ph}"
            params.append(int(min_subscribers))

        sql += " ORDER BY id DESC LIMIT 150"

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
        min_subscribers=min_subscribers,
        sel_topic=topic
    )

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
