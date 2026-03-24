import os
import sqlite3
from datetime import datetime, timedelta
from functools import wraps

import requests
from flask import Flask, g, redirect, render_template, request, session, url_for, flash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "industrial_h3ll_change_me")
DATABASE = os.getenv("DATABASE_PATH", "industrial_h3ll.db")

GITHUB_OWNER = "Industri4l-H3ll-Xpl0it3rs"
GITHUB_REPO = "Industri4l-H3ll-Xpl0it3rs"
GITHUB_API = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}"

_cache = {
    "exploits": {"expires": datetime.min, "data": []},
    "tools": {"expires": datetime.min, "data": []},
}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            author TEXT NOT NULL,
            created_at TEXT NOT NULL,
            views INTEGER NOT NULL DEFAULT 0
        );
        """
    )
    db.commit()

    admin_seeds = [("gr1tx", "gr1tx"), ("infrar3dd", "infrar3dd")]
    for username, password in admin_seeds:
        db.execute(
            "INSERT OR IGNORE INTO admins (username, password) VALUES (?, ?)",
            (username, password),
        )

    article_exists = db.execute("SELECT COUNT(*) AS c FROM articles").fetchone()["c"]
    if article_exists == 0:
        db.execute(
            """
            INSERT INTO articles (title, content, author, created_at, views)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "[BOOT] Добро пожаловать в Industri4l_h3ll",
                "Лента исследований по ИБ запущена. Здесь публикуются разборы, эксплойты и заметки red team.",
                "gr1tx",
                datetime.utcnow().isoformat(),
                0,
            ),
        )

    db.commit()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "admin_username" not in session:
            flash("Сначала войдите в админ-панель.", "error")
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)

    return wrapped


def github_get(path, params=None):
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    response = requests.get(f"{GITHUB_API}{path}", params=params, headers=headers, timeout=15)
    response.raise_for_status()
    return response.json()


def fetch_repo_items(kind):
    now = datetime.utcnow()
    cached = _cache[kind]
    if cached["expires"] > now:
        return cached["data"]

    target_dir = "exploits" if kind == "exploits" else "tools"
    data = []

    try:
        contents = github_get(f"/contents/{target_dir}")
    except requests.RequestException:
        contents = []

    for item in contents:
        if item.get("type") != "file":
            continue
        path = item["path"]
        last_date = None
        try:
            commit_data = github_get("/commits", params={"path": path, "per_page": 1})
            if commit_data:
                last_date = commit_data[0]["commit"]["committer"]["date"]
        except requests.RequestException:
            pass

        data.append(
            {
                "name": item["name"],
                "path": path,
                "html_url": item.get("html_url"),
                "download_url": item.get("download_url"),
                "updated_at": last_date,
                "size": item.get("size", 0),
            }
        )

    data.sort(key=lambda x: x.get("updated_at") or "", reverse=True)
    cached["data"] = data
    cached["expires"] = now + timedelta(minutes=10)
    return data


@app.before_request
def setup():
    init_db()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/exploits")
def exploits():
    items = fetch_repo_items("exploits")
    q = request.args.get("q", "").strip().lower()
    sort = request.args.get("sort", "new")

    if q:
        items = [item for item in items if q in item["name"].lower()]

    if sort == "old":
        items.sort(key=lambda x: x.get("updated_at") or "")
    else:
        items.sort(key=lambda x: x.get("updated_at") or "", reverse=True)

    return render_template("exploits.html", items=items, q=q, sort=sort)


@app.route("/tools")
def tools():
    items = fetch_repo_items("tools")
    q = request.args.get("q", "").strip().lower()
    if q:
        items = [item for item in items if q in item["name"].lower()]
    return render_template("tools.html", items=items, q=q)


@app.route("/articles")
def articles():
    db = get_db()
    rows = db.execute("SELECT id, title, content, author, created_at, views FROM articles ORDER BY created_at DESC").fetchall()
    db.execute("UPDATE articles SET views = views + 1")
    db.commit()
    return render_template("articles.html", articles=rows)


@app.route("/help")
def help_page():
    return render_template("help.html")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        db = get_db()
        admin = db.execute(
            "SELECT * FROM admins WHERE username = ? AND password = ?", (username, password)
        ).fetchone()
        if admin:
            session["admin_username"] = admin["username"]
            return redirect(url_for("admin_dashboard"))
        flash("Неверный логин или пароль", "error")
    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin_dashboard():
    db = get_db()
    action = request.form.get("action", "")

    if request.method == "POST":
        if action == "create_article":
            title = request.form.get("title", "").strip()
            content = request.form.get("content", "").strip()
            if title and content:
                db.execute(
                    "INSERT INTO articles (title, content, author, created_at, views) VALUES (?, ?, ?, ?, ?)",
                    (title, content, session["admin_username"], datetime.utcnow().isoformat(), 0),
                )
                db.commit()
                flash("Статья опубликована", "success")
                return redirect(url_for("admin_dashboard"))
            flash("Заполните заголовок и текст статьи", "error")

        elif action == "delete_article":
            article_id = request.form.get("article_id", "").strip()
            db.execute("DELETE FROM articles WHERE id = ?", (article_id,))
            db.commit()
            flash("Статья удалена", "success")
            return redirect(url_for("admin_dashboard"))

    article_count = db.execute("SELECT COUNT(*) AS c FROM articles").fetchone()["c"]
    total_views = db.execute("SELECT COALESCE(SUM(views), 0) AS c FROM articles").fetchone()["c"]
    top_articles = db.execute(
        "SELECT title, views FROM articles ORDER BY views DESC, created_at DESC LIMIT 5"
    ).fetchall()

    repo_exploits = len(fetch_repo_items("exploits"))
    repo_tools = len(fetch_repo_items("tools"))

    stats = {
        "article_count": article_count,
        "total_views": total_views,
        "repo_exploits": repo_exploits,
        "repo_tools": repo_tools,
    }

    all_articles = db.execute(
        "SELECT id, title, author, created_at, views FROM articles ORDER BY created_at DESC"
    ).fetchall()

    return render_template(
        "admin_dashboard.html",
        stats=stats,
        top_articles=top_articles,
        articles=all_articles,
        admin_username=session.get("admin_username"),
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
