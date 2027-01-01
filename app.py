import os
import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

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
:root{--bg:#101827;--panel:#152238;--card:#1a2942;--mint:#35d6c0;--peri:#a9b8ff;--coral:#ff897a;--text:#f4f7ff;--muted:#aab7cf}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(ellipse at 75% 10%,#1a2b50 0,transparent 40%),var(--bg);color:var(--text);font-family:system-ui,-apple-system,Segoe UI,sans-serif;height:100vh;overflow:hidden}
header{height:68px;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:0 22px;border-bottom:1px solid #273954;background:#101827}
.brand{font-size:22px;font-weight:800;white-space:nowrap}.brand span{color:var(--mint)}
.actions{display:flex;gap:9px;align-items:center}
button{border:0;border-radius:12px;padding:11px 14px;font-weight:700;cursor:pointer}
button:disabled{opacity:.55;cursor:not-allowed}
.primary{background:var(--mint);color:#09252a;box-shadow:0 0 18px #35d6c044}
.ghost{background:#1b2a43;color:var(--text);border:1px solid #354768}
.close{background:var(--mint);color:#09252a;border-radius:50%;width:40px;height:40px;padding:0;font-size:21px}
.layout{height:calc(100vh - 68px);display:flex}
.sidebar{width:220px;flex-shrink:0;background:#0c1525;border-right:1px solid #263a59;padding:18px 13px;display:flex;flex-direction:column;gap:12px}
.logo{font-size:30px;text-align:center;margin:14px 0 20px}.logo span{color:var(--mint)}
.nav{width:100%;text-align:left;background:#17243a;color:var(--text);padding:13px;border:1px solid #263957}
.nav.active{background:var(--mint);color:#09252a}
.small{margin-top:auto;color:var(--muted);font-size:12px;text-align:center;padding:12px}
.main{position:relative;flex:1;min-width:0;display:flex;flex-direction:column}
.history{position:absolute;z-index:5;top:0;left:14px;right:14px;transform:translateY(-115%);opacity:0;pointer-events:none;transition:transform .32s ease,opacity .25s ease;background:#111d32f5;border:1px solid var(--mint);border-radius:0 0 20px 20px;box-shadow:0 14px 40px #0008;padding:17px;max-height:68%;overflow:auto}
.history.open{transform:translateY(0);opacity:1;pointer-events:auto}
.history-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}
.history-head h2{margin:0;font-size:19px}
.history-list{display:flex;flex-direction:column;gap:8px}
.history-row{display:flex;align-items:center;gap:8px;background:var(--card);border:1px solid #2b4163;border-radius:12px;padding:8px}
.history-open{flex:1;min-width:0;text-align:left;background:transparent;color:var(--text);padding:8px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.delete{background:transparent;color:var(--coral);padding:8px}
.empty{color:var(--muted);padding:18px;text-align:center}
.chat{flex:1;overflow:auto;padding:28px max(18px,5vw);display:flex;flex-direction:column;gap:14px}
.welcome{margin:auto;text-align:center;max-width:680px}
.orb{font-size:62px;color:var(--mint);text-shadow:0 0 28px #35d6c0aa}
.welcome h1{font-size:clamp(28px,5vw,44px);margin:8px}
.welcome h1 span{color:var(--mint)}
.welcome p{color:var(--muted)}
.chips{display:flex;flex-wrap:wrap;justify-content:center;gap:9px;margin-top:22px}
.chip{background:var(--card);color:var(--peri);border:1px solid #34496b}
.msg{max-width:82%;padding:12px 16px;border-radius:16px;white-space:pre-wrap;line-height:1.5;overflow-wrap:anywhere}
.bot{align-self:flex-start;background:var(--card);border:1px solid #2b4163}
.user{align-self:flex-end;background:var(--peri);color:#101827}
.composer-wrap{padding:12px 22px 22px}
.composer{display:flex;gap:9px;padding:9px;border:1px solid var(--mint);border-radius:18px;background:#111d32;box-shadow:0 0 20px #35d6c022}
.composer input{flex:1;min-width:0;background:transparent;border:0;outline:0;color:var(--text);padding:12px;font-size:16px}
.composer button{min-width:48px}
@media(max-width:650px){.sidebar{width:62px;padding:12px 6px}.logo{font-size:0;margin:10px 0 20px}.logo:after{content:"A";font-size:30px;color:var(--mint)}.nav{font-size:0;text-align:center;padding:14px 3px}.nav:before{font-size:18px}.small{display:none}header{padding:0 10px}.brand{font-size:18px}.actions{gap:5px}.actions button{padding:10px 9px;font-size:12px}.chat{padding:20px 12px}.composer-wrap{padding:10px}.history{left:6px;right:6px}.msg{max-width:94%}}
</style>
</head>
<body>
<header>
  <div class="brand">✦ Adora <span>AI</span></div>
  <div class="actions">
    <button class="ghost" id="historyBtn">◷ History</button>
    <button class="primary" id="newBtn">＋ New Chat</button>
  </div>
</header>
<div class="layout">
  <aside class="sidebar">
    <div class="logo">✦ Adora <span>AI</span></div>
    <button class="nav active">⌂　Chat</button>
    <button class="nav" id="sideHistory">◷　History</button>
    <div class="small">Powered by Gemini<br><br><span style="color:var(--mint)">● Online</span></div>
  </aside>
  <main class="main">
    <section class="history" id="historyPanel">
      <div class="history-head"><h2>◷ Chat History</h2><button class="close" id="closeHistory" aria-label="Close history">×</button></div>
      <div class="history-list" id="historyList"></div>
    </section>
    <div class="chat" id="chat">
      <div class="welcome" id="welcome">
        <div class="orb">✧</div><h1>Hello! I'm <span>Adora</span></h1>
        <h2>Your Smart AI Assistant</h2><p>Ask me anything — I'm here to help.</p>
        <div class="chips">
          <button class="chip" data-prompt="Help me learn something new">✦ Learn</button>
          <button class="chip" data-prompt="Give me ideas for my project">⌕ Explore</button>
          <button class="chip" data-prompt="Help me write some Python code">⌘ Code</button>
        </div>
      </div>
    </div>
    <div class="composer-wrap">
      <form class="composer" id="form">
        <input id="input" placeholder="Message Adora…" autocomplete="off" required>
        <button class="primary" id="sendBtn" type="submit">➤</button>
      </form>
    </div>
  </main>
</div>
<script>
const chatEl=document.getElementById("chat");
const input=document.getElementById("input");
const panel=document.getElementById("historyPanel");
const list=document.getElementById("historyList");
const STORAGE_KEY="adora_chats_v2";
let chats=[];
let activeChatId=null;
let busy=false;

function loadSavedChats(){
  try{
    const saved=JSON.parse(localStorage.getItem(STORAGE_KEY)||"[]");
    chats=Array.isArray(saved)?saved.filter(c=>c&&typeof c.id==="string"&&Array.isArray(c.messages)):[];
  }catch(e){chats=[];}
}
function saveChats(){
  try{localStorage.setItem(STORAGE_KEY,JSON.stringify(chats));}
  catch(e){alert("Browser storage is full. Please delete some old chats.");}
}
function currentChat(){return chats.find(c=>c.id===activeChatId)||null;}
function showHistory(open){
  panel.classList.toggle("open",open);
  if(open)renderHistory();
}
function showWelcome(){
  chatEl.innerHTML='<div class="welcome" id="welcome"><div class="orb">✧</div><h1>Hello! I\\'m <span>Adora</span></h1><h2>Your Smart AI Assistant</h2><p>Ask me anything — I\\'m here to help.</p><div class="chips"><button class="chip" data-prompt="Help me learn something new">✦ Learn</button><button class="chip" data-prompt="Give me ideas for my project">⌕ Explore</button><button class="chip" data-prompt="Help me write some Python code">⌘ Code</button></div></div>';
  bindPromptButtons();
}
function addMessage(text,role){
  document.getElementById("welcome")?.remove();
  const el=document.createElement("div");
  el.className="msg "+(role==="assistant"?"bot":"user");
  el.textContent=text;
  chatEl.appendChild(el);
  chatEl.scrollTop=chatEl.scrollHeight;
  return el;
}
function renderActiveChat(){
  const c=currentChat();
  if(!c){showWelcome();return;}
  chatEl.innerHTML="";
  c.messages.forEach(m=>addMessage(m.content,m.role));
}
function newChat(){
  activeChatId=null;
  showWelcome();
  showHistory(false);
  input.focus();
}
function renderHistory(){
  list.innerHTML="";
  const sorted=[...chats].sort((a,b)=>b.updatedAt-a.updatedAt);
  if(!sorted.length){list.innerHTML='<div class="empty">No saved chats yet.</div>';return;}
  sorted.forEach(c=>{
    const row=document.createElement("div");row.className="history-row";
    const open=document.createElement("button");open.className="history-open";open.textContent=c.title||"New conversation";
    open.onclick=()=>{activeChatId=c.id;renderActiveChat();showHistory(false);};
    const del=document.createElement("button");del.className="delete";del.textContent="Delete";
    del.onclick=()=>{
      if(!confirm("Delete this conversation?"))return;
      chats=chats.filter(item=>item.id!==c.id);
      if(activeChatId===c.id){activeChatId=null;showWelcome();}
      saveChats();renderHistory();
    };
    row.append(open,del);list.append(row);
  });
}
function bindPromptButtons(){
  document.querySelectorAll("[data-prompt]").forEach(b=>b.onclick=()=>{input.value=b.dataset.prompt;input.focus();});
}
document.getElementById("historyBtn").onclick=()=>showHistory(!panel.classList.contains("open"));
document.getElementById("sideHistory").onclick=()=>showHistory(!panel.classList.contains("open"));
document.getElementById("closeHistory").onclick=()=>showHistory(false);
document.getElementById("newBtn").onclick=newChat;
bindPromptButtons();

document.getElementById("form").addEventListener("submit",async e=>{
  e.preventDefault();
  if(busy)return;
  const text=input.value.trim();
  if(!text)return;
  busy=true;
  document.getElementById("sendBtn").disabled=true;
  input.value="";
  let c=currentChat();
  if(!c){
    c={id:crypto.randomUUID(),title:text.slice(0,55)+(text.length>55?"…":""),messages:[],updatedAt:Date.now()};
    chats.push(c);activeChatId=c.id;
  }
  c.messages.push({role:"user",content:text});
  c.updatedAt=Date.now();
  saveChats();
  addMessage(text,"user");
  const pending=addMessage("Thinking…","assistant");
  try{
    const history=c.messages.slice(-20).map(m=>({role:m.role,content:m.content}));
    const response=await fetch("/api/chat",{
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({messages:history})
    });
    const data=await response.json();
    if(!response.ok)throw new Error(data.error||"Request failed");
    pending.textContent=data.reply;
    c.messages.push({role:"assistant",content:data.reply});
    c.updatedAt=Date.now();
    saveChats();
  }catch(err){
    pending.textContent="Sorry, something went wrong: "+err.message;
    c.messages.pop();
    saveChats();
  }finally{
    busy=false;
    document.getElementById("sendBtn").disabled=false;
    input.focus();
  }
});
loadSavedChats();
</script>
</body>
</html>
"""

@app.get("/")
def home():
    return render_template_string(HTML_PAGE)


@app.post("/api/chat")
def chat():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return jsonify({"error": "Server API key is not configured."}), 500

    data = request.get_json(silent=True) or {}
    messages = data.get("messages")
    if not isinstance(messages, list) or not messages:
        return jsonify({"error": "No chat messages were provided."}), 400
    if len(messages) > 20:
        return jsonify({"error": "Too many messages in this request."}), 400

    contents = []
    for item in messages:
        if not isinstance(item, dict):
            return jsonify({"error": "Invalid message format."}), 400
        role = item.get("role")
        content = item.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            return jsonify({"error": "Invalid message format."}), 400
        content = content.strip()
        if not content or len(content) > 12000:
            return jsonify({"error": "Message is empty or too long."}), 400
        contents.append({
            "role": "model" if role == "assistant" else "user",
            "parts": [{"text": content}]
        })

    if contents[-1]["role"] != "user":
        return jsonify({"error": "The latest message must be from the user."}), 400

    try:
        response = requests.post(
            GEMINI_URL,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                "contents": contents
            },
            timeout=45
        )
        if not response.ok:
            return jsonify({
                "error": f"Gemini API returned status {response.status_code}."
            }), 502
        result = response.json()
        reply = result["candidates"][0]["content"]["parts"][0]["text"]
    except requests.RequestException:
        return jsonify({"error": "Could not connect to Gemini. Please try again."}), 502
    except (KeyError, IndexError, TypeError, ValueError):
        return jsonify({"error": "Gemini returned an unexpected response."}), 502

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
