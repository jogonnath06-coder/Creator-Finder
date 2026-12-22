# 🎯 Influencer Finder Tool

A professional, database-driven web application built with **Python (Flask)** and **SQLite**, styled with **Tailwind CSS**, designed for agencies and marketers to discover, manage, and track content creators across social media platforms.

---

## ✨ Features

- **Professional Dashboard UI:** Clean, modern interface inspired by top-tier CRM tools (Sidebar, stats, sleek tables).
- **SQLite Database Integration:** Persistent storage for influencer profiles.
- **Advanced Attributes:** Manage Creator Name, Handle, Platform (Instagram, YouTube, TikTok, LinkedIn), Followers count, Average Likes, Engagement Rate, Email contact, and Account Type.
- **Search & Filter:** Real-time filtering and search capabilities.
- **Cloud-Ready (Render):** Configured with Gunicorn and environment variables for seamless cloud deployment.

---

## 🚀 Local Installation & Running

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/influencer-finder.git
   cd influencer-finder
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python code.py
   ```

4. Open your browser and go to: `http://127.0.0.1:5000`

---

## ☁️ Deployment on Render

1. Push your repository to GitHub.
2. In [Render](https://render.com), click **New +** > **Blueprint**.
3. Connect your GitHub repository.
4. Render will automatically read `render.yaml` and set up the Web Service.
5. Once live, access your web app via the provided Render URL!

---

## 📁 Project Structure

```text
├── code.py              # Main Flask application & UI template
├── requirements.txt     # Python dependencies
├── render.yaml          # Render blueprint configuration
└── .gitignore           # Git ignore rules
```
