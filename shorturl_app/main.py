from fastapi import FastAPI, HTTPException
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
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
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

def generate_short_id(length=6):
    chars = string.ascii_letters + string.digits
    conn = sqlite3.connect(DB_PATH)
    while True:
        short_id = ''.join(random.choice(chars) for _ in range(length))
        res = conn.execute("SELECT 1 FROM urls WHERE short_id = ?", (short_id,)).fetchone()
        if res is None:
            conn.close()
            return short_id

@app.post("/shorten")
def shorten(req: URLReq):
    full_url = req.url
    if not full_url.startswith(("http://", "https://")):
        full_url = "https://" + full_url
    
    short_id = generate_short_id()
    
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT INTO urls (short_id, full_url, clicks) VALUES (?, ?, ?)", (short_id, full_url, 0))
    conn.commit()
    conn.close()
    return {"short_id": short_id}

@app.get("/{short_id}")
def redirect(short_id: str):
    conn = sqlite3.connect(DB_PATH)
    res = conn.execute("SELECT full_url, clicks FROM urls WHERE short_id = ?", (short_id,)).fetchone()
    
    if res:
        full_url, clicks = res
        conn.execute("UPDATE urls SET clicks = ? WHERE short_id = ?", (clicks + 1, short_id))
        conn.commit()
        conn.close()
        return RedirectResponse(full_url)
    
    conn.close()
    raise HTTPException(404, "Link not found")

@app.get("/stats/{short_id}")
def stats(short_id: str):
    conn = sqlite3.connect(DB_PATH)
    res = conn.execute("SELECT full_url, clicks FROM urls WHERE short_id = ?", (short_id,)).fetchone()
    conn.close()
    if res:
        return {"short_id": short_id, "full_url": res[0], "clicks": res[1]}
    raise HTTPException(404, "Stats not found")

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
                const link = window.location.origin + '/' + data.short_id;
                const resDiv = document.getElementById('res');
                resDiv.style.display = 'block';
                resDiv.innerHTML = `Твоя ссылка: <br><a href="${link}" target="_blank">${link}</a>`;
            }
        </script>
    </body>
    </html>
    """