from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
import sqlite3
import random
import string
import os

app = FastAPI(title="Froggy Links 🐸")

DB_PATH = "/app/data/shorturl.db"

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            short_id TEXT PRIMARY KEY,
            full_url TEXT NOT NULL,
            clicks INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

init_db()

class URLReq(BaseModel):
    url: str

def generate_short_id(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    cur = conn.cursor()
    while True:
        short_id = ''.join(random.choice(chars) for _ in range(length))
        cur.execute("SELECT 1 FROM urls WHERE short_id = ?", (short_id,))
        if cur.fetchone() is None:
            conn.close()
            return short_id

@app.post("/shorten")
def shorten(req: URLReq, request: Request):
    full_url = req.url.strip()

    if not full_url.startswith(("http://", "https://")):
        full_url = "https://" + full_url

    short_id = generate_short_id()

    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO urls (short_id, full_url, clicks) VALUES (?, ?, 0)",
        (short_id, full_url)
    )
    conn.commit()
    conn.close()

    base_url = str(request.base_url).rstrip("/")

    return {
        "short_id": short_id,
        "short_url": f"{base_url}/{short_id}"
    }

@app.get("/{short_id}")
def redirect_to_url(short_id: str):
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    cur = conn.cursor()
    cur.execute(
        "SELECT full_url, clicks FROM urls WHERE short_id = ?",
        (short_id,)
    )
    row = cur.fetchone()

    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Link not found")

    full_url, clicks = row

    cur.execute(
        "UPDATE urls SET clicks = clicks + 1 WHERE short_id = ?",
        (short_id,)
    )
    conn.commit()
    conn.close()

    return RedirectResponse(url=full_url, status_code=302)

@app.get("/stats/{short_id}")
def stats(short_id: str):
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    cur = conn.cursor()
    cur.execute(
        "SELECT full_url, clicks FROM urls WHERE short_id = ?",
        (short_id,)
    )
    row = cur.fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Stats not found")

    full_url, clicks = row

    return {
        "short_id": short_id,
        "full_url": full_url,
        "clicks": clicks
    }

@app.get("/", response_class=HTMLResponse)
def ui():
    return """
    <html>
    <head>
        <title>Froggy Links 🐸</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { background: #fffde7; font-family: sans-serif; }
            .frog-card { background: #d4e157; border-radius: 20px; padding: 30px; border: 4px solid #827717; margin-top: 50px; }
            h1 { color: #33691e; }
        </style>
    </head>
    <body class="container text-center">
        <div class="frog-card mx-auto" style="max-width: 500px;">
            <h1>🐸 Froggy Link</h1>
            <input id="u" class="form-control mb-3" placeholder="Вставь ссылку (например google.com)">
            <button class="btn btn-dark w-100" onclick="go()">Сократить!</button>
            <div id="res" class="mt-4 p-3 bg-white rounded border border-dark" style="display:none;"></div>
        </div>
        <script>
            async function go() {
                const url = document.getElementById('u').value;
                if(!url) return alert("Введите URL");
                const resp = await fetch('/shorten', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({url})
                });
                const data = await resp.json();
                const link = data.short_url;
                const resDiv = document.getElementById('res');
                resDiv.style.display = 'block';
                resDiv.innerHTML = `Твоя ссылка: <br><a href="${link}" target="_blank">${link}</a>`;
            }
        </script>
    </body>
    </html>
    """
