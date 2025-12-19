from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
import sqlite3
import string
import random
import os

app = FastAPI(title="Modern Shortener")
DB_PATH = "/app/data/shorturl.db"

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute('CREATE TABLE IF NOT EXISTS urls (id TEXT PRIMARY KEY, full_url TEXT, clicks INTEGER DEFAULT 0)')
    conn.commit()
    conn.close()

init_db()

class URLRequest(BaseModel):
    url: str

def generate_id():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=5))

# --- API ---

@app.post("/shorten")
def shorten(req: URLRequest):
    short_id = generate_id()
    conn = sqlite3.connect(DB_PATH)
    conn.execute('INSERT INTO urls (id, full_url, clicks) VALUES (?, ?, ?)', (short_id, req.url, 0))
    conn.commit()
    conn.close()
    return {"id": short_id}

@app.get("/stats/{short_id}")
def get_stats(short_id: str):
    conn = sqlite3.connect(DB_PATH)
    res = conn.execute('SELECT clicks, full_url FROM urls WHERE id = ?', (short_id,)).fetchone()
    conn.close()
    if not res: raise HTTPException(404)
    return {"clicks": res[0], "url": res[1]}

@app.get("/{short_id}")
def redirect_to_url(short_id: str):
    conn = sqlite3.connect(DB_PATH)
    res = conn.execute('SELECT full_url FROM urls WHERE id = ?', (short_id,)).fetchone()
    if res:
        conn.execute('UPDATE urls SET clicks = clicks + 1 WHERE id = ?', (short_id,))
        conn.commit()
        conn.close()
        return RedirectResponse(url=res[0])
    conn.close()
    return HTMLResponse("<h1>URL не найден</h1>", status_code=404)

# --- UI ---

@app.get("/", response_class=HTMLResponse)
def index():
    return """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Flash Link | Сокращатель</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                height: 100vh; display: flex; align-items: center; font-family: 'Inter', sans-serif; color: white;
            }
            .glass-card {
                background: rgba(255, 255, 255, 0.1); backdrop-filter: blur(10px);
                border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.2);
                padding: 40px; box-shadow: 0 8px 32px rgba(0,0,0,0.3); width: 100%; max-width: 500px; margin: auto;
            }
            .btn-accent { 
                background: #00f2fe; border: none; color: #333; font-weight: bold; border-radius: 10px;
                transition: 0.3s;
            }
            .btn-accent:hover { background: #4facfe; transform: translateY(-2px); }
            .result-box { 
                display: none; background: rgba(0,0,0,0.2); border-radius: 10px; padding: 15px; margin-top: 20px; 
            }
            input { background: rgba(255,255,255,0.2) !important; border: none !important; color: white !important; }
            input::placeholder { color: rgba(255,255,255,0.6); }
        </style>
    </head>
    <body>
        <div class="glass-card text-center">
            <h1 class="mb-4">⚡ Flash Link</h1>
            <p class="mb-4 text-white-50">Вставьте длинную ссылку, чтобы сделать её короткой</p>
            
            <div class="input-group mb-3">
                <input type="text" id="urlInput" class="form-control form-control-lg" placeholder="https://example.com/very-long-link">
                <button class="btn btn-accent px-4" onclick="shorten()">GO</button>
            </div>

            <div id="resultBox" class="result-box text-start">
                <small class="text-white-50">Ваша ссылка:</small>
                <div class="d-flex align-items-center justify-content-between">
                    <a id="shortLink" href="#" target="_blank" class="text-info fw-bold text-decoration-none"></a>
                    <button class="btn btn-sm btn-outline-light" onclick="copy()">Copy</button>
                </div>
                <hr>
                <div id="statsInfo" class="small">Кликнули: <span id="clickCount">0</span> раз</div>
            </div>
        </div>

        <script>
            async function shorten() {
                const url = document.getElementById('urlInput').value;
                if(!url) return;

                const res = await fetch('/shorten', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({url: url})
                });
                const data = await res.json();
                
                const fullShortUrl = window.location.origin + '/' + data.id;
                document.getElementById('shortLink').innerText = fullShortUrl;
                document.getElementById('shortLink').href = fullShortUrl;
                document.getElementById('resultBox').style.display = 'block';
                
                // Обновляем статистику
                updateStats(data.id);
            }

            async function updateStats(id) {
                const res = await fetch('/stats/' + id);
                const data = await res.json();
                document.getElementById('clickCount').innerText = data.clicks;
            }

            function copy() {
                const text = document.getElementById('shortLink').innerText;
                navigator.clipboard.writeText(text);
                alert('Скопировано!');
            }
        </script>
    </body>
    </html>
    """