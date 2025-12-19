from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import sqlite3
import os

app = FastAPI(title="Froggy ToDo 🐸")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = "/app/data/todo.db"

app.mount("/static", StaticFiles(directory=BASE_DIR), name="static")

# ---------- DATABASE ----------

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- MODELS ----------

class Item(BaseModel):
    title: str
    description: Optional[str] = ""
    completed: bool = False

class Note(BaseModel):
    content: str

# ---------- API ----------

@app.post("/items")
def create_item(item: Item):
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    conn = get_db()
    conn.execute(
        "INSERT INTO items (title, description, completed, created_at) VALUES (?, ?, ?, ?)",
        (item.title, item.description, int(item.completed), now)
    )
    conn.commit()
    conn.close()
    return {"ok": True}

@app.get("/items")
def get_items():
    conn = get_db()
    rows = conn.execute("SELECT * FROM items ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    conn = get_db()
    conn.execute(
        "UPDATE items SET title=?, description=?, completed=? WHERE id=?",
        (item.title, item.description, int(item.completed), item_id)
    )
    conn.commit()
    conn.close()
    return {"ok": True}

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    conn = get_db()
    conn.execute("DELETE FROM items WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
    return {"ok": True}

@app.post("/notes")
def create_note(note: Note):
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    conn = get_db()
    conn.execute(
        "INSERT INTO notes (content, created_at) VALUES (?, ?)",
        (note.content, now)
    )
    conn.commit()
    conn.close()
    return {"ok": True}

@app.get("/notes")
def get_notes():
    conn = get_db()
    rows = conn.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    conn = get_db()
    conn.execute("DELETE FROM notes WHERE id=?", (note_id,))
    conn.commit()
    conn.close()
    return {"ok": True}

# ---------- UI ----------

@app.get("/", response_class=HTMLResponse)
def ui():
    return """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>Froggy ToDo 🐸</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
body {
    background: #f0f4f8;
    font-family: Segoe UI, sans-serif;
}
.header {
    background: white;
    padding: 30px;
    text-align: center;
    border-bottom: 5px solid #4CAF50;
}
.header img {
    max-width: 320px;
    width: 100%;
    height: auto;
}
.card {
    border-radius: 20px;
    border: none;
    box-shadow: 0 10px 25px rgba(0,0,0,0.05);
    height: 100%;
}
.completed {
    text-decoration: line-through;
    color: #9aa5b1;
}
.time {
    font-size: 0.75rem;
    color: #6b7280;
}
</style>
</head>

<body>

<div class="header">
    <img src="/static/froggy_clown.png"
         onerror="this.src='https://via.placeholder.com/400x250?text=Frog'">
    <h2 class="mt-3">Froggy ToDo & Notes 🐸</h2>
</div>

<div class="container mt-4">
<div class="row g-4">

<div class="col-md-6">
<div class="card p-4">
<h4>🎯 Дела</h4>

<input id="taskTitle" class="form-control mb-2" placeholder="Название">
<input id="taskDesc" class="form-control mb-2" placeholder="Описание">
<button class="btn btn-success w-100 mb-3" onclick="addTask()">Добавить</button>

<ul id="taskList" class="list-group list-group-flush"></ul>
</div>
</div>

<div class="col-md-6">
<div class="card p-4">
<h4>🧠 Мысли</h4>

<textarea id="noteContent" class="form-control mb-2" rows="3"
placeholder="Напиши мысль"></textarea>
<button class="btn btn-primary w-100 mb-3" onclick="addNote()">Сохранить</button>

<div id="noteList"></div>
</div>
</div>

</div>
</div>

<script>
async function loadData() {
    const tasks = await fetch('/items').then(r => r.json());
    taskList.innerHTML = tasks.map(t => `
        <li class="list-group-item d-flex justify-content-between">
            <div>
                <input type="checkbox" ${t.completed ? 'checked' : ''}
                onclick="toggleTask(${t.id}, '${t.title}', '${t.description}', ${t.completed})">
                <span class="${t.completed ? 'completed' : ''}">
                    <b>${t.title}</b> ${t.description ? '— ' + t.description : ''}
                </span>
                <div class="time">${t.created_at}</div>
            </div>
            <button class="btn btn-sm btn-outline-danger"
            onclick="delTask(${t.id})">✖</button>
        </li>
    `).join('');

    const notes = await fetch('/notes').then(r => r.json());
    noteList.innerHTML = notes.map(n => `
        <div class="p-3 mb-3 bg-white rounded shadow-sm">
            <div>${n.content}</div>
            <div class="d-flex justify-content-between mt-2">
                <span class="time">${n.created_at}</span>
                <button class="btn btn-sm btn-outline-danger"
                onclick="delNote(${n.id})">✖</button>
            </div>
        </div>
    `).join('');
}

async function addTask() {
    if (!taskTitle.value) return;
    await fetch('/items', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({
            title: taskTitle.value,
            description: taskDesc.value
        })
    });
    taskTitle.value = '';
    taskDesc.value = '';
    loadData();
}

async function toggleTask(id, title, description, completed) {
    await fetch('/items/' + id, {
        method:'PUT',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({
            title, description, completed: !completed
        })
    });
    loadData();
}

async function delTask(id) {
    await fetch('/items/' + id, {method:'DELETE'});
    loadData();
}

async function addNote() {
    if (!noteContent.value) return;
    await fetch('/notes', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({content: noteContent.value})
    });
    noteContent.value = '';
    loadData();
}

async function delNote(id) {
    await fetch('/notes/' + id, {method:'DELETE'});
    loadData();
}

loadData();
</script>

</body>
</html>
"""
