import os
import sqlite3
import uuid
from datetime import datetime, timezone

import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
DB_PATH = os.environ.get("ADORA_DB_PATH", "adora.db")
GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-3.5-flash-lite:generateContent"
)
SYSTEM_PROMPT = (
    "Your name is Adora, created by Adnan. Be friendly, helpful, clear, "
    "and concise. Reply in the same language the user uses "
    "(English, Hindi, Hinglish, or Urdu)."
)

HTML_PAGE = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Adora AI</title>
<style>
:root{--bg:#101827;--panel:#152238;--panel2:#1a2942;--mint:#35d6c0;--peri:#a9b8ff;--coral:#ff897a;--text:#f4f7ff;--muted:#aab7cf}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 75% 10%,#1a2b50 0,transparent 40%),var(--bg);color:var(--text);font-family:system-ui,-apple-system,Segoe UI,sans-serif;height:100vh;overflow:hidden}
header{height:68px;display:flex;align-items:center;justify-content:space-between;padding:0 22px;border-bottom:1px solid #273954;background:#101827ef}
.brand{font-size:22px;font-weight:800}.brand span{color:var(--mint)}.actions{display:flex;gap:10px;align-items:center}
button{border:0;border-radius:12px;padding:11px 15px;font-weight:700;cursor:pointer}
.primary{background:var(--mint);color:#09252a;box-shadow:0 0 18px #35d6c044}.ghost{background:#1b2a43;color:var(--text);border:1px solid #354768}.close{background:var(--mint);color:#09252a;border-radius:50%;width:40px;height:40px;padding:0;font-size:21px}
.layout{height:calc(100vh - 68px);display:flex}.sidebar{width:245px;flex-shrink:0;background:#0c1525;border-right:1px solid #263a59;padding:22px 15px;display:flex;flex-direction:column;gap:12px}
.logo{font-size:35px;text-align:center;margin:16px 0 22px}.logo span{color:var(--mint)}.nav{width:100%;text-align:left;background:#17243a;color:var(--text);padding:14px;border:1px solid #263957}.nav.active{background:var(--mint);color:#09252a}.small{margin-top:auto;color:var(--muted);font-size:12px;text-align:center;padding:12px}
.main{position:relative;flex:1;min-width:0;display:flex;flex-direction:column}
.history{position:absolute;z-index:5;top:0;left:14px;right:14px;transform:translateY(-115%);opacity:0;pointer-events:none;transition:transform .32s ease,opacity .25s ease;background:#111d32f5;border:1px solid var(--mint);border-radius:0 0 20px 20px;box-shadow:0 14px 40px #0008;padding:17px;max-height:65%;overflow:auto}
.history.open{transform:translateY(0);opacity:1;pointer-events:auto}.history-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}.history-head h2{margin:0;font-size:19px}.history-list{display:flex;flex-direction:column;gap:8px}.history-row{display:flex;align-items:center;gap:10px;background:#1a2942;border:1px solid #2b4163;border-radius:12px;padding:10px}.history-open{flex:1;min-width:0;text-align:left;background:transparent;color:var(--text);padding:7px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.delete{background:transparent;color:var(--coral);padding:8px}.empty{color:var(--muted);padding:18px;text-align:center}
.chat{flex:1;overflow:auto;padding:28px max(18px,5vw);display:flex;flex-direction:column;gap:14px}.welcome{margin:auto;text-align:center;max-width:680px}.orb{font-size:62px;color:var(--mint);text-shadow:0 0 28px #35d6c0aa}.welcome h1{font-size:clamp(28px,5vw,44px);margin:8px}.welcome h1 span{color:var(--mint)}.welcome p{color:var(--muted)}.chips{display:flex;flex-wrap:wrap;justify-content:center;gap:9px;margin-top:22px}.chip{background:#1a2942;color:var(--peri);border:1px solid #34496b}
.msg{max-width:82%;padding:12px 16px;border-radius:16px;white-space:pre-wrap;line-height:1.5;overflow-wrap:anywhere}.bot{align-self:flex-start;background:#1a2942;border:1px solid #2b4163}.user{align-self:flex-end;background:#a9b8ff;color:#101827}
.composer-wrap{padding:12px 22px 22px}.composer{display:flex;gap:9px;padding:9px;border:1px solid var(--mint);border-radius:18px;background:#111d32;box-shadow:0 0 20px #35d6c022}.composer input{flex:1;min-width:0;background:transparent;border:0;outline:0;color:var(--text);padding:12px;font-size:16px}.composer button{min-width:48px}
@media(max-width:650px){.sidebar{width:68px;padding:12px 7px}.logo{font-size:0;margin:10px 0 20px}.logo:after{content:"A";font-size:30px;color:var(--mint)}.nav{font-size:0;text-align:center;padding:14px 3px}.small{display:none}header{padding:0 12px}.brand{font-size:19px}.chat{padding:20px 12px}.composer-wrap{padding:10px}.history{left:6px;right:6px}}
</style>
</head>
<body>
<header><div class="brand">✦ Adora <span>AI</span></div><div class="actions"><button class="ghost" id="historyBtn">◷ Chat History</button><button class="primary" id="newBtn">＋ New Chat</button></div></header>
<div class="layout">
<aside class="sidebar"><div class="logo">✦ Adora <span>AI</span></div><button class="nav active">⌂　Chat</button><button class="nav" id="sideHistory">◷　History</button><div class="small">Powered by Gemini 3.5 Flash Lite<br><br><span style="color:var(--mint)">● Online</span></div></aside>
<main class="main">
<section class="history" id="historyPanel"><div class="history-head"><h2>◷ Chat History</h2><button class="close" id="closeHistory" aria-label="Close history">×</button></div><div class="history-list" id="historyList"><div class="empty">Loading chats…</div></div></section>
<div class="chat" id="chat"><div class="welcome" id="welcome"><div class="orb">✧</div><h1>Hello! I'm <span>Adora</span></h1><h2>Your Smart AI Assistant</h2><p>Ask me anything — I'm here to help.</p><div class="chips"><button class="chip" data-prompt="Help me learn something new">✦ Learn</button><button class="chip" data-prompt="Give me ideas for my project">⌕ Explore</button><button class="chip" data-prompt="Help me write some Python code">⌘ Code</button></div></div></div>
<div class="composer-wrap"><form class="composer" id="form"><input id="input" placeholder="Message Adora…" autocomplete="off" required><button class="primary" type="submit">➤</button></form></div>
</main></div>
<script>
const chat=document.getElementById("chat"),input=document.getElementById("input"),panel=document.getElementById("historyPanel"),list=document.getElementById("historyList");
const storageKey="adora_session_id";
let sessionId=localStorage.getItem(storageKey)||crypto.randomUUID();
let activeChatId=null;
localStorage.setItem(storageKey,sessionId);
function showHistory(open){panel.classList.toggle("open",open);if(open)loadHistory();}
function addMsg(text,role){document.getElementById("welcome")?.remove();const d=document.createElement("div");d.className="msg "+role;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d;}
function resetView(){activeChatId=null;chat.innerHTML='<div class="welcome" id="welcome"><div class="orb">✧</div><h1>Hello! I\\'m <span>Adora</span></h1><h2>Your Smart AI Assistant</h2><p>Ask me anything — I\\'m here to help.</p></div>';showHistory(false);input.focus();}
async function loadHistory(){try{const r=await fetch("/api/chats?session_id="+encodeURIComponent(sessionId));const data=await r.json();list.innerHTML="";if(!r.ok)throw Error();if(!data.chats.length){list.innerHTML='<div class="empty">No saved chats yet.</div>';return;}data.chats.forEach(c=>{const row=document.createElement("div");row.className="history-row";const open=document.createElement("button");open.className="history-open";open.textContent=c.title;open.onclick=()=>openChat(c.id);const del=document.createElement("button");del.className="delete";del.textContent="Delete";del.onclick=()=>deleteChat(c.id);row.append(open,del);list.append(row);});}catch(e){list.innerHTML='<div class="empty">History could not be loaded.</div>';}}
async function openChat(id){try{const r=await fetch("/api/chats/"+id+"?session_id="+encodeURIComponent(sessionId));const data=await r.json();if(!r.ok)throw Error();activeChatId=id;chat.innerHTML="";data.messages.forEach(m=>addMsg(m.content,m.role==="assistant"?"bot":"user"));panel.classList.remove("open");}catch(e){alert("Could not open this chat.");}}
async function deleteChat(id){if(!confirm("Delete this conversation?"))return;try{const r=await fetch("/api/chats/"+id+"?session_id="+encodeURIComponent(sessionId),{method:"DELETE"});if(!r.ok)throw Error();if(activeChatId===id)resetView();await loadHistory();}catch(e){alert("Could not delete chat.");}}
document.getElementById("historyBtn").onclick=()=>showHistory(!panel.classList.contains("open"));
document.getElementById("sideHistory").onclick=()=>showHistory(!panel.classList.contains("open"));
document.getElementById("closeHistory").onclick=()=>showHistory(false);
document.getElementById("newBtn").onclick=resetView;
document.querySelectorAll("[data-prompt]").forEach(b=>b.onclick=()=>{input.value=b.dataset.prompt;input.focus();});
document.getElementById("form").addEventListener("submit",async e=>{e.preventDefault();const text=input.value.trim();if(!text)return;input.value="";addMsg(text,"user");const pending=addMsg("Thinking…","bot");try{const r=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text,session_id:sessionId,chat_id:activeChatId})});const data=await r.json();if(!r.ok)throw Error(data.error||"Request failed");activeChatId=data.chat_id;pending.textContent=data.reply;}catch(err){pending.textContent="Sorry, something went wrong: "+err.message;}}); 
</script>
</body></html>
"""

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    with get_db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS chats(
            id TEXT PRIMARY KEY, session_id TEXT NOT NULL, title TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT NOT NULL,
            role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(chat_id) REFERENCES chats(id) ON DELETE CASCADE)""")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_chats_session ON chats(session_id,updated_at)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_chat ON messages(chat_id,id)")

def clean_uuid(value):
    try:
        return str(uuid.UUID(str(value)))
    except (ValueError, TypeError, AttributeError):
        return None

@app.get("/")
def home():
    return render_template_string(HTML_PAGE)

@app.get("/api/chats")
def list_chats():
    sid = clean_uuid(request.args.get("session_id"))
    if not sid:
        return jsonify({"error": "Invalid session."}), 400
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id,title,updated_at FROM chats WHERE session_id=? ORDER BY updated_at DESC",
            (sid,)
        ).fetchall()
    return jsonify({"chats": [dict(row) for row in rows]})

@app.get("/api/chats/<chat_id>")
def read_chat(chat_id):
    sid, cid = clean_uuid(request.args.get("session_id")), clean_uuid(chat_id)
    if not sid or not cid:
        return jsonify({"error": "Invalid chat or session."}), 400
    with get_db() as conn:
        exists = conn.execute("SELECT id FROM chats WHERE id=? AND session_id=?", (cid, sid)).fetchone()
        if not exists:
            return jsonify({"error": "Chat not found."}), 404
        rows = conn.execute("SELECT role,content FROM messages WHERE chat_id=? ORDER BY id", (cid,)).fetchall()
    return jsonify({"messages": [dict(row) for row in rows]})

@app.delete("/api/chats/<chat_id>")
def remove_chat(chat_id):
    sid, cid = clean_uuid(request.args.get("session_id")), clean_uuid(chat_id)
    if not sid or not cid:
        return jsonify({"error": "Invalid chat or session."}), 400
    with get_db() as conn:
        cur = conn.execute("DELETE FROM chats WHERE id=? AND session_id=?", (cid, sid))
        if cur.rowcount == 0:
            return jsonify({"error": "Chat not found."}), 404
    return jsonify({"ok": True})

@app.post("/api/chat")
def chat():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return jsonify({"error": "Server GEMINI_API_KEY is not set."}), 500
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    sid = clean_uuid(data.get("session_id"))
    cid = clean_uuid(data.get("chat_id")) if data.get("chat_id") else None
    if not message or not sid:
        return jsonify({"error": "Message or session is invalid."}), 400
    if len(message) > 12000:
        return jsonify({"error": "Message is too long."}), 400

    now = datetime.now(timezone.utc).isoformat()
    with get_db() as conn:
        if cid:
            owned = conn.execute("SELECT id FROM chats WHERE id=? AND session_id=?", (cid, sid)).fetchone()
            if not owned:
                return jsonify({"error": "Chat not found."}), 404
        else:
            cid = str(uuid.uuid4())
            title = message[:55] + ("…" if len(message) > 55 else "")
            conn.execute(
                "INSERT INTO chats(id,session_id,title,created_at,updated_at) VALUES(?,?,?,?,?)",
                (cid, sid, title, now, now)
            )
        conn.execute(
            "INSERT INTO messages(chat_id,role,content,created_at) VALUES(?,?,?,?)",
            (cid, "user", message, now)
        )
        history = conn.execute(
            "SELECT role,content FROM messages WHERE chat_id=? ORDER BY id DESC LIMIT 20",
            (cid,)
        ).fetchall()
        conn.execute("UPDATE chats SET updated_at=? WHERE id=?", (now, cid))

    contents = [
        {"role": "model" if row["role"] == "assistant" else "user",
         "parts": [{"text": row["content"]}]}
        for row in reversed(history)
    ]
    try:
        response = requests.post(
            GEMINI_URL,
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json={"system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]}, "contents": contents},
            timeout=45
        )
        if not response.ok:
            return jsonify({"error": f"Gemini API error ({response.status_code})."}), 502
        result = response.json()
        reply = result["candidates"][0]["content"]["parts"][0]["text"]
    except requests.RequestException:
        return jsonify({"error": "Could not connect to Gemini. Please try again."}), 502
    except (KeyError, IndexError, ValueError):
        return jsonify({"error": "Gemini returned an unexpected response."}), 502

    with get_db() as conn:
        conn.execute(
            "INSERT INTO messages(chat_id,role,content,created_at) VALUES(?,?,?,?)",
            (cid, "assistant", reply, datetime.now(timezone.utc).isoformat())
        )
    return jsonify({"reply": reply, "chat_id": cid})

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
