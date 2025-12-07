import os
import mysql.connector
from flask import Flask, render_template_string, request, redirect, url_for

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "kubeapp"),
    )

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            content VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    init_db()
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == "POST":
        content = request.form.get("content", "").strip()
        if content:
            cur.execute("INSERT INTO notes (content) VALUES (%s)", (content,))
            conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for("index"))

    cur.execute("SELECT content, created_at FROM notes ORDER BY created_at DESC LIMIT 10")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    html = """
<!doctype html>
<html lang="fi">
  <head>
    <meta charset="utf-8">
    <title>Kubernetes + kontti-MySQL – muistiinpanot</title>
    <style>
      :root {
          --bg: #020617;
          --card-bg: rgba(15,23,42,0.92);
          --accent: #22c55e;
          --accent-soft: rgba(34, 197, 94, 0.2);
          --text: #e5e7eb;
          --muted: #9ca3af;
      }
      * { box-sizing: border-box; }
      html, body {
          margin: 0;
          padding: 0;
          height: 100%;
          font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
          color: var(--text);
          overflow-x: hidden;
      }
      body {
          background: #000;
      }
      #matrix-bg {
          position: fixed;
          inset: 0;
          z-index: -1;
          background: radial-gradient(circle at top, rgba(34,197,94,0.08), transparent 55%);
      }
      header {
          background: rgba(15, 23, 42, 0.9);
          border-bottom: 1px solid #1f2937;
          padding: 1rem 2rem;
          display: flex;
          justify-content: space-between;
          align-items: center;
          position: sticky;
          top: 0;
          backdrop-filter: blur(8px);
          z-index: 10;
      }
      header h1 {
          margin: 0;
          font-size: 1.1rem;
      }
      header a {
          color: var(--muted);
          text-decoration: none;
          font-size: 0.9rem;
      }
      header a:hover {
          text-decoration: underline;
      }
      main {
          max-width: 900px;
          margin: 2rem auto 3rem;
          padding: 0 1.5rem 3rem;
      }
      .card {
          background: var(--card-bg);
          border-radius: 24px;
          padding: 24px 28px;
          margin-bottom: 24px;
          box-shadow: 0 18px 40px rgba(0,0,0,0.45);
          border: 1px solid rgba(148, 163, 184, 0.25);
      }
      .card-header-row {
          display: flex;
          justify-content: flex-start;
          align-items: center;
          margin-bottom: 12px;
      }
      .card-tag {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          font-size: 0.75rem;
          padding: 4px 10px;
          border-radius: 9999px;
          background: #020617;
          border: 1px solid #374151;
          color: var(--muted);
          text-transform: uppercase;
          letter-spacing: .06em;
      }
      .card-title {
          font-size: 1.4rem;
          font-weight: 700;
          margin: 4px 0 8px;
      }
      .card-text {
          font-size: 0.95rem;
          color: #d1d5db;
          margin: 0 0 16px;
          line-height: 1.5;
      }
      .card-subtitle {
          font-size: 1rem;
          margin-top: 1.5rem;
          margin-bottom: 0.75rem;
      }
      .card-actions {
          display: flex;
          flex-wrap: wrap;
          gap: 10px;
          margin-top: 8px;
          align-items: center;
      }
      .btn {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          padding: 8px 16px;
          border-radius: 9999px;
          font-size: 0.9rem;
          font-weight: 500;
          text-decoration: none;
          border: 1px solid transparent;
          cursor: pointer;
          transition: background 0.15s ease, border-color 0.15s, transform 0.08s ease;
      }
      .btn-primary {
          background: var(--accent);
          color: #052e16;
      }
      .btn-primary:hover {
          background: #16a34a;
          transform: translateY(-1px);
      }
      .btn-secondary {
          background: transparent;
          color: var(--text);
          border-color: #4b5563;
      }
      .btn-secondary:hover {
          background: rgba(15,23,42,0.9);
          border-color: #6b7280;
          transform: translateY(-1px);
      }
      .form-row {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
          margin-top: 12px;
      }
      input[type="text"] {
          flex: 1 1 220px;
          padding: 8px 10px;
          border-radius: 9999px;
          border: 1px solid #4b5563;
          background: #020617;
          color: var(--text);
          font-size: 0.9rem;
      }
      input[type="text"]::placeholder {
          color: var(--muted);
      }
      input[type="text"]:focus {
          outline: none;
          border-color: var(--accent);
          box-shadow: 0 0 0 1px var(--accent-soft);
      }
      .notes-list {
          list-style: none;
          padding-left: 0;
          margin: 0;
      }
      .notes-item {
          padding: 8px 10px;
          border-radius: 12px;
          background: rgba(15,23,42,0.85);
          border: 1px solid rgba(55,65,81,0.8);
          display: flex;
          flex-direction: column;
          gap: 2px;
      }
      .notes-item + .notes-item {
          margin-top: 8px;
      }
      .note-time {
          font-size: 0.75rem;
          color: var(--muted);
          font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      }
      .note-text {
          font-size: 0.9rem;
      }
      .note-empty {
          color: var(--muted);
          font-size: 0.9rem;
      }
      @media (max-width: 640px) {
          header {
              padding: 0.75rem 1rem;
          }
          main {
              padding: 0 1rem 2rem;
          }
          .card {
              padding: 18px 18px;
          }
      }
    </style>
  </head>
  <body>
    <div id="matrix-bg"></div>
    <header>
      <h1>Harjoitus 6 – Kubernetes + MySQL</h1>
      <a href="/">← Takaisin etusivulle</a>
    </header>
    <main>
      <section class="card">
        <div class="card-header-row">
          <span class="card-tag">Harjoitus 6</span>
        </div>
        <h2 class="card-title">Kubernetes + kontti-MySQL – muistiinpanot</h2>
        <p class="card-text">
          Tämä sivu pyörii Kubernetes-klusterissa Flask-kontissa ja käyttää MySQL-konttia muistiinpanojen tallentamiseen.
          Lomakkeella lisätyt merkinnät tallennetaan tietokantaan ja näytetään alla olevassa listassa.
        </p>
        <form method="post">
          <div class="form-row">
            <input type="text" name="content" placeholder="Kirjoita muistiinpano" required>
            <button type="submit" class="btn btn-primary">Tallenna</button>
          </div>
        </form>
        <h3 class="card-subtitle">Viimeisimmät muistiinpanot</h3>
        <ul class="notes-list">
        {% for content, created_at in rows %}
          <li class="notes-item">
            <span class="note-time">{{ created_at }}</span>
            <span class="note-text">{{ content }}</span>
          </li>
        {% else %}
          <li class="note-empty">Ei vielä muistiinpanoja.</li>
        {% endfor %}
        </ul>
      </section>
    </main>
  </body>
</html>
"""
    return render_template_string(html, rows=rows)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
