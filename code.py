from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_PATH = "influencers.db"

# প্রফেশনাল ড্যাশবোর্ড ডিজাইন (Tailwind CSS সহ)
HTML = """
<!DOCTYPE html>
<html lang="bn">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Influencer Finder Pro</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-zinc-50 text-zinc-900 font-sans flex h-screen overflow-hidden">

    <!-- Sidebar -->
    <aside class="w-16 bg-white border-r border-zinc-200 flex flex-col items-center py-6 gap-6">
        <div class="w-10 h-10 bg-indigo-600 rounded-xl flex items-center justify-center text-white font-bold text-lg shadow-md">🎯</div>
        <div class="flex flex-col gap-4 text-zinc-400">
            <a href="#" class="p-2 hover:bg-zinc-100 rounded-lg text-indigo-600">🏠</a>
            <a href="#" class="p-2 hover:bg-zinc-100 rounded-lg">📊</a>
            <a href="#" class="p-2 hover:bg-zinc-100 rounded-lg">⭐</a>
            <a href="#" class="p-2 hover:bg-zinc-100 rounded-lg">⚙️</a>
        </div>
    </aside>

    <!-- Main Content Area -->
    <div class="flex-1 flex flex-col overflow-hidden">
        
        <!-- Header -->
        <header class="h-16 bg-white border-b border-zinc-200 flex items-center justify-between px-8">
            <div>
                <h1 class="text-xl font-bold text-zinc-800">Advanced profile search</h1>
                <p class="text-xs text-zinc-500">Find potential content creators to invite to your agency</p>
            </div>
            <div class="flex items-center gap-4">
                <span class="bg-zinc-900 text-white text-xs font-semibold px-3 py-1.5 rounded-full">Pro Workspace</span>
            </div>
        </header>

        <!-- Content Body -->
        <main class="flex-1 overflow-y-auto p-8">
            
            <!-- Add Form Card -->
            <div class="bg-white rounded-2xl border border-zinc-200 p-6 mb-8 shadow-sm">
                <h2 class="text-md font-semibold mb-4 text-zinc-700">➕ নতুন ইনফ্লুয়েন্সার যোগ করুন</h2>
                <form action="/add" method="POST" class="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <input type="text" name="name" placeholder="নাম (যেমন: Cristiano Ronaldo)" required class="border border-zinc-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
                    <input type="text" name="handle" placeholder="হ্যান্ডেল (যেমন: @cristiano)" required class="border border-zinc-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
                    <select name="platform" class="border border-zinc-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
                        <option value="Instagram">Instagram</option>
                        <option value="YouTube">YouTube</option>
                        <option value="TikTok">TikTok</option>
                        <option value="LinkedIn">LinkedIn</option>
                    </select>
                    <input type="text" name="followers" placeholder="ফলোয়ার্স (যেমন: 658M)" required class="border border-zinc-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
                    <input type="text" name="avg_likes" placeholder="এভারেজ লাইক (যেমন: 7.6M)" class="border border-zinc-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
                    <input type="text" name="engagement_rate" placeholder="এনগেজমেন্ট রেট (যেমন: 1.2%)" class="border border-zinc-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
                    <input type="text" name="email" placeholder="ইমেইল (বা No email)" class="border border-zinc-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
                    <select name="account_type" class="border border-zinc-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
                        <option value="Creator">Creator</option>
                        <option value="Business">Business</option>
                    </select>
                    <div class="md:col-span-4 flex justify-end">
                        <button type="submit" class="bg-indigo-600 hover:bg-indigo-700 text-white font-medium px-6 py-2 rounded-lg text-sm shadow-sm transition">সংরক্ষণ করুন</button>
                    </div>
                </form>
            </div>

            <!-- Table Section -->
            <div class="bg-white rounded-2xl border border-zinc-200 shadow-sm overflow-hidden">
                <div class="p-6 border-b border-zinc-200 flex justify-between items-center">
                    <h3 class="font-semibold text-zinc-800">সর্বমোট ফলাফল: <span class="text-indigo-600">{{ influencers|length }} জন</span></h3>
                </div>
                <table class="w-full text-sm text-left border-collapse">
                    <thead class="bg-zinc-50 border-b border-zinc-200 text-zinc-500 text-xs uppercase tracking-wider">
                        <tr>
                            <th class="p-4 font-semibold">Creator</th>
                            <th class="p-4 font-semibold">Platform</th>
                            <th class="p-4 font-semibold">Followers</th>
                            <th class="p-4 font-semibold">Average likes</th>
                            <th class="p-4 font-semibold">Engagement rate</th>
                            <th class="p-4 font-semibold">Email</th>
                            <th class="p-4 font-semibold">Account type</th>
                            <th class="p-4 font-semibold text-right">Action</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-zinc-100">
                        {% for inf in influencers %}
                        <tr class="hover:bg-zinc-50/80 transition">
                            <td class="p-4 flex items-center gap-3">
                                <div class="w-9 h-9 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center font-bold text-xs">
                                    {{ inf[1][0] }}
                                </div>
                                <div>
                                    <div class="font-semibold text-zinc-900">{{ inf[1] }}</div>
                                    <div class="text-zinc-400 text-xs">{{ inf[2] }}</div>
                                </div>
                            </td>
                            <td class="p-4">
                                <span class="px-2.5 py-1 rounded-full text-xs font-medium bg-pink-50 text-pink-700">{{ inf[3] }}</span>
                            </td>
                            <td class="p-4 font-medium text-zinc-700">{{ inf[4] }}</td>
                            <td class="p-4 text-zinc-600">{{ inf[5] }}</td>
                            <td class="p-4 text-zinc-600">{{ inf[6] }}</td>
                            <td class="p-4 text-rose-500 font-medium text-xs">{{ inf[7] }}</td>
                            <td class="p-4">
                                <span class="px-2.5 py-1 rounded-full text-xs font-medium bg-zinc-100 text-zinc-700">{{ inf[8] }}</span>
                            </td>
                            <td class="p-4 text-right">
                                <a href="/delete/{{ inf[0] }}" class="text-red-500 hover:text-red-700 text-xs font-semibold px-2 py-1 rounded bg-red-50 hover:bg-red-100">ডিলিট</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="8" class="p-8 text-center text-zinc-400">কোনো ইনফ্লুয়েন্সার পাওয়া যায়নি। উপরে ফর্ম থেকে যোগ করুন।</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>

        </main>
    </div>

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
    avg_likes = request.form['avg_likes'] or 'N/A'
    engagement_rate = request.form['engagement_rate'] or 'N/A'
    email = request.form['email'] or 'No email'
    account_type = request.form['account_type']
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

import os

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)