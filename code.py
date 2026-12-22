from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get("INFLUENCER_SECRET_KEY", "dev-secret-change-me")
DB_PATH = "influencers.db"

# প্রফেশনাল SaaS ড্যাশবোর্ড ডিজাইন (User-এর দেওয়া রেফারেন্স ইমেজ অনুযায়ী হুবহু লুক)
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Influencer Finder - Advanced Profile Search</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
</head>
<body class="bg-slate-50 text-slate-800 font-sans flex h-screen overflow-hidden">

    <!-- Sidebar -->
    <aside class="w-16 bg-white border-r border-slate-200 flex flex-col items-center py-5 gap-6 z-10">
        <div class="w-10 h-10 bg-indigo-600 rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-md">⚡</div>
        <div class="flex flex-col gap-4 text-slate-400">
            <a href="#" class="p-2.5 hover:bg-slate-100 rounded-xl text-indigo-600 bg-indigo-50"><i data-lucide="home" class="w-5 h-5"></i></a>
            <a href="#" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="users" class="w-5 h-5"></i></a>
            <a href="#" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="search" class="w-5 h-5"></i></a>
            <a href="#" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="bookmark" class="w-5 h-5"></i></a>
            <a href="#" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="mail" class="w-5 h-5"></i></a>
            <a href="#" class="p-2.5 hover:bg-slate-100 rounded-xl"><i data-lucide="bar-chart-2" class="w-5 h-5"></i></a>
        </div>
    </aside>

    <!-- Main Content Area -->
    <div class="flex-1 flex flex-col overflow-hidden">

        <!-- Top Navigation Bar -->
        <header class="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8 z-10">
            <div class="flex items-center gap-3">
                <span class="text-sm font-semibold text-slate-700">Jogonnath's workspace</span>
                <span class="text-xs bg-slate-100 text-slate-500 px-2 py-0.5 rounded">Free Plan</span>
            </div>
            <div class="flex items-center gap-4">
                <div class="flex items-center gap-1 bg-amber-50 text-amber-800 border border-amber-200 px-3 py-1 rounded-full text-xs font-semibold">
                    <span>⚡</span> 0
                </div>
                <div class="bg-slate-900 text-white px-3 py-1 rounded-full text-xs font-semibold flex items-center gap-2">
                    <span>📋</span> 7 Pending tasks
                </div>
                <div class="bg-indigo-50 text-indigo-700 border border-indigo-200 px-3 py-1 rounded-full text-xs font-semibold">
                    €4.91 EUR
                </div>
                <div class="w-8 h-8 rounded-full bg-emerald-500 text-white flex items-center justify-center font-bold text-sm shadow">
                    J
                </div>
            </div>
        </header>

        <!-- Content Body -->
        <main class="flex-1 overflow-y-auto p-8 bg-slate-50">

            <!-- Hero Title & Tutorials -->
            <div class="mb-6 flex justify-between items-start">
                <div>
                    <h1 class="text-2xl font-bold text-slate-900">Advanced profile search</h1>
                    <p class="text-sm text-slate-500 mt-0.5">Find potential content creators to invite to your agency</p>
                </div>
                <div class="flex gap-3">
                    <button class="bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 text-xs font-semibold px-4 py-2 rounded-lg shadow-sm flex items-center gap-2">
                        ▶ View tutorial 1
                    </button>
                    <button class="bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 text-xs font-semibold px-4 py-2 rounded-lg shadow-sm flex items-center gap-2">
                        ▶ See tutorial 2
                    </button>
                </div>
            </div>

            <!-- Advanced Filter & Search Bar Box -->
            <div class="bg-white rounded-2xl border border-slate-200 p-6 mb-6 shadow-sm">
                <div class="flex items-center gap-3 mb-5">
                    <button class="bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold px-4 py-2.5 rounded-xl shadow-sm flex items-center gap-2 transition">
                        <i data-lucide="filter" class="w-4 h-4"></i> Search with advanced filters
                    </button>
                    <button class="bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold px-4 py-2.5 rounded-xl transition flex items-center gap-1">
                        Search multiple profiles <span class="bg-emerald-100 text-emerald-800 text-[10px] px-1.5 py-0.5 rounded font-bold">New</span>
                    </button>
                    <button class="bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold px-4 py-2.5 rounded-xl transition flex items-center gap-1">
                        Search content <span class="bg-emerald-100 text-emerald-800 text-[10px] px-1.5 py-0.5 rounded font-bold">New</span>
                    </button>
                </div>

                <!-- Enabled Social Networks & Dropdowns -->
                <div class="text-xs font-semibold text-slate-500 mb-2">Enabled social networks</div>
                <div class="grid grid-cols-2 md:grid-cols-6 gap-3 mb-4">
                    <div class="border border-indigo-200 bg-indigo-50/50 rounded-xl px-3 py-2 text-xs font-medium flex items-center justify-between text-indigo-900">
                        <span>📷 INSTAGRAM</span> <span>▼</span>
                    </div>
                    <div class="border border-slate-200 rounded-xl px-3 py-2 text-xs font-medium flex items-center justify-between text-slate-600 bg-white">
                        <span>Followers</span> <span>▼</span>
                    </div>
                    <div class="border border-slate-200 rounded-xl px-3 py-2 text-xs font-medium flex items-center justify-between text-slate-600 bg-white">
                        <span>Audience country</span> <span>▼</span>
                    </div>
                    <div class="border border-slate-200 rounded-xl px-3 py-2 text-xs font-medium flex items-center justify-between text-slate-600 bg-white">
                        <span>Audience city</span> <span>▼</span>
                    </div>
                    <div class="border border-slate-200 rounded-xl px-3 py-2 text-xs font-medium flex items-center justify-between text-slate-600 bg-white">
                        <span>Audience age</span> <span>▼</span>
                    </div>
                    <button class="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold rounded-xl text-xs flex items-center justify-center gap-1 shadow transition">
                        Search Creators 🔍
                    </button>
                </div>

                <!-- Topic Search & Add Influencer Modal Trigger / Quick Form -->
                <form action="/add" method="POST" class="grid grid-cols-1 md:grid-cols-12 gap-3 pt-3 border-t border-slate-100">
                    <div class="md:col-span-3">
                        <input type="text" name="name" placeholder="Creator Name (e.g., Cristiano)" required class="w-full border border-slate-200 rounded-xl px-3.5 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                    </div>
                    <div class="md:col-span-2">
                        <input type="text" name="handle" placeholder="Handle (@username)" required class="w-full border border-slate-200 rounded-xl px-3.5 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                    </div>
                    <div class="md:col-span-2">
                        <select name="platform" class="w-full border border-slate-200 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                            <option value="Instagram">Instagram</option>
                            <option value="YouTube">YouTube</option>
                            <option value="TikTok">TikTok</option>
                            <option value="LinkedIn">LinkedIn</option>
                        </select>
                    </div>
                    <div class="md:col-span-2">
                        <input type="text" name="followers" placeholder="Followers (e.g. 658M)" required class="w-full border border-slate-200 rounded-xl px-3.5 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                    </div>
                    <div class="md:col-span-3 flex gap-2">
                        <input type="text" name="avg_likes" placeholder="Avg likes" class="w-full border border-slate-200 rounded-xl px-3.5 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50">
                        <button type="submit" class="bg-slate-900 hover:bg-slate-800 text-white font-medium px-4 py-2 rounded-xl text-xs whitespace-nowrap shadow transition">
                            + Add Creator
                        </button>
                    </div>
                </form>
            </div>

            <!-- Table Header Stats & Controls -->
            <div class="flex justify-between items-center mb-4">
                <div class="text-sm font-semibold text-slate-700">
                    <span class="text-indigo-600 font-bold">{{ influencers|length }}</span> Results found in database
                </div>
                <div class="flex items-center gap-3">
                    <button class="bg-white border border-slate-200 text-slate-700 text-xs font-medium px-4 py-2 rounded-xl shadow-sm">
                        Guardar todos los resultados en una lista
                    </button>
                    <div class="text-xs text-slate-500 flex items-center gap-1 bg-white border border-slate-200 px-3 py-2 rounded-xl shadow-sm">
                        Sort by: <span class="font-bold text-slate-800">Followers ▼</span>
                    </div>
                </div>
            </div>

            <!-- Table Section -->
            <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden mb-12">
                <table class="w-full text-sm text-left border-collapse">
                    <thead class="bg-slate-50/80 border-b border-slate-200 text-slate-500 text-xs uppercase tracking-wider">
                        <tr>
                            <th class="p-4 font-semibold w-12 text-center"><input type="checkbox" class="rounded border-slate-300"></th>
                            <th class="p-4 font-semibold">Creator</th>
                            <th class="p-4 font-semibold">Followers</th>
                            <th class="p-4 font-semibold">Average likes</th>
                            <th class="p-4 font-semibold">Engagement rate</th>
                            <th class="p-4 font-semibold">Email</th>
                            <th class="p-4 font-semibold">Account type</th>
                            <th class="p-4 font-semibold text-right">Actions</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {% for inf in influencers %}
                        <tr class="hover:bg-slate-50/80 transition">
                            <td class="p-4 text-center"><input type="checkbox" class="rounded border-slate-300"></td>
                            <td class="p-4 flex items-center gap-3">
                                <div class="w-10 h-10 rounded-full bg-gradient-to-tr from-pink-500 to-purple-600 text-white flex items-center justify-center font-bold text-sm shadow">
                                    {{ inf[1][0] }}
                                </div>
                                <div>
                                    <div class="font-bold text-slate-900 flex items-center gap-1.5">
                                        {{ inf[1] }} <span class="text-xs text-indigo-600">✔</span>
                                    </div>
                                    <div class="text-slate-400 text-xs">{{ inf[2] }}</div>
                                </div>
                            </td>
                            <td class="p-4 font-bold text-slate-800">{{ inf[4] }}</td>
                            <td class="p-4 text-slate-600 font-medium">{{ inf[5] }}</td>
                            <td class="p-4 text-slate-600 font-medium">{{ inf[6] }}</td>
                            <td class="p-4 text-rose-500 font-medium text-xs">{{ inf[7] }}</td>
                            <td class="p-4">
                                <span class="px-3 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">{{ inf[8] }}</span>
                            </td>
                            <td class="p-4 text-right flex items-center justify-end gap-3">
                                <a href="#" class="text-indigo-600 hover:text-indigo-800 text-xs font-semibold">View details</a>
                                <a href="/delete/{{ inf[0] }}" class="text-slate-400 hover:text-red-600 text-xs">🗑️</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="8" class="p-12 text-center text-slate-400">
                                <div class="text-4xl mb-2">🔍</div>
                                <div class="font-medium text-slate-600">কোনো ইনফ্লুয়েন্সার পাওয়া যায়নি।</div>
                                <p class="text-xs text-slate-400 mt-1">উপরের ফর্ম থেকে নতুন ইনফ্লুয়েন্সার যোগ করুন।</p>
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
            platform TEXT,
            followers TEXT,
            avg_likes TEXT,
            engagement_rate TEXT,
            email TEXT,
            account_type TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect(DB_PATH)
    influencers = conn.execute("SELECT * FROM influencers ORDER BY id DESC").fetchall()
    conn.close()
    return render_template_string(HTML, influencers=influencers)

@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    handle = request.form['handle']
    platform = request.form['platform']
    followers = request.form['followers']
    avg_likes = request.form['avg_likes'] or '315K'
    engagement_rate = request.form['engagement_rate'] or '0.5%'
    email = request.form['email'] or 'No email'
    account_type = 'Creator'
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT INTO influencers (name, handle, platform, followers, avg_likes, engagement_rate, email, account_type, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, handle, platform, followers, avg_likes, engagement_rate, email, account_type, created_at))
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
