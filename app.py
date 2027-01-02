import os
import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Adora AI</title>
<style>
:root{--bg:#101827;--panel:#172338;--mint:#35D6C0;--lav:#A9B8FF;--coral:#FF897A;--text:#eef4ff;--muted:#9baac1}
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;background:var(--bg);color:var(--text);font-family:Inter,system-ui,Arial,sans-serif}
body{overflow:hidden}.app{height:100dvh;min-height:0;display:flex;flex-direction:column}
header{height:64px;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 16px;border-bottom:1px solid #ffffff12;background:#101827;z-index:5}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:20px;letter-spacing:.3px}.brand .o{display:inline-flex;width:27px;height:27px;border:2px solid var(--mint);border-radius:50%;align-items:center;justify-content:center;box-shadow:0 0 15px #35d6c055}
.robot-face{width:17px;height:13px;border-radius:7px;background:linear-gradient(145deg,#dceaff,#6c8eb9);position:relative;display:inline-block;box-shadow:0 0 9px #35d6c0aa}
.robot-face:before{content:"";position:absolute;width:3px;height:3px;border-radius:50%;background:#1767ff;left:3px;top:4px;box-shadow:7px 0 #1767ff,0 0 5px #38a5ff}
.robot-face:after{content:"";position:absolute;width:6px;height:2px;border-bottom:1px solid #244a75;border-radius:50%;left:5px;bottom:2px}
.actions{display:flex;gap:8px}button{border:1px solid #ffffff20;background:#1b2a40;color:var(--text);border-radius:11px;padding:10px 13px;font-weight:650;cursor:pointer}button.primary{background:var(--mint);color:#09201e;border:0}button:active{transform:scale(.98)}
main{flex:1;min-height:0;display:flex;flex-direction:column;max-width:900px;width:100%;margin:auto;padding:0 14px}
.messages{flex:1;min-height:0;overflow-y:auto;padding:25px 2px 16px;scroll-behavior:smooth}
.welcome{min-height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:25px}
.welcome .orb{width:78px;height:78px;border:1px solid #35d6c077;border-radius:27px;display:grid;place-items:center;background:radial-gradient(circle at 35% 25%,#365d77,#172338 70%);box-shadow:0 0 40px #35d6c022;font-size:32px;color:var(--mint)}
.welcome h1{font-size:clamp(28px,6vw,42px);margin:18px 0 5px}.welcome h1 span{color:var(--mint)}.welcome h2{font-size:16px;color:var(--lav);font-weight:600;margin:0}.welcome p{color:var(--muted);max-width:420px;line-height:1.6}
.chips{display:flex;gap:9px;flex-wrap:wrap;justify-content:center;margin-top:13px}.chip{background:#1a2a40;color:var(--lav)}
.msg{max-width:85%;padding:13px 15px;border-radius:16px;margin:0 0 13px;white-space:pre-wrap;line-height:1.55;overflow-wrap:anywhere}.user{margin-left:auto;background:#1d4a50;border:1px solid #35d6c044}.assistant{margin-right:auto;background:#1a2940;border:1px solid #ffffff12}
.composer{flex:none;display:flex;gap:9px;padding:10px 0 max(12px,env(safe-area-inset-bottom));background:var(--bg)}
#prompt{flex:1;min-width:0;resize:none;max-height:130px;border:1px solid #ffffff20;background:#172338;color:var(--text);border-radius:15px;padding:13px 14px;font:inherit;outline:none}#prompt:focus{border-color:var(--mint)}
#send{min-width:68px}.hint{text-align:center;color:#71819a;font-size:11px;padding:0 0 8px}
.history{position:fixed;z-index:10;left:0;right:0;top:0;max-height:78dvh;overflow:auto;background:#172338;border:1px solid #ffffff20;border-radius:0 0 22px 22px;padding:18px;transform:translateY(-110%);transition:transform .38s cubic-bezier(.2,.8,.2,1);box-shadow:0 20px 60px #0008}
.history.open{transform:translateY(0)}.history-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}.history-row{display:flex;align-items:center;gap:8px;padding:9px 0;border-top:1px solid #ffffff12}.history-row .open-chat{flex:1;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.del{background:#482b36;color:var(--coral);border-color:#ff897a44;padding:8px 10px}
.backdrop{position:fixed;inset:0;background:#02071288;z-index:9;opacity:0;pointer-events:none;transition:opacity .3s}.backdrop.show{opacity:1;pointer-events:auto}
#intro{position:fixed;inset:0;z-index:30;background:radial-gradient(ellipse at 50% 45%,#233b55,#101827 68%);display:flex;align-items:center;justify-content:center;overflow:hidden;transition:opacity .8s}
.stage{position:relative;width:min(92vw,520px);height:min(78vh,560px);display:flex;align-items:center;justify-content:center}
.curtain{position:absolute;inset:0;background:linear-gradient(100deg,#1c2b45,#344a68,#17253a);z-index:2;transform-origin:top;animation:curtain 1.4s 2.4s forwards;box-shadow:0 10px 30px #0008}
.curtain:before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,#ffffff08 0 4px,transparent 4px 38px)}
.logoReveal{font-size:clamp(48px,12vw,76px);font-weight:850;letter-spacing:-3px;color:#f0f5ff;text-shadow:0 0 24px #35d6c044;opacity:0;animation:logoIn .8s 3.1s forwards;z-index:1}
.logoReveal .letterO{display:inline-flex;width:.78em;height:.78em;vertical-align:-.02em;border:4px solid var(--mint);border-radius:50%;align-items:center;justify-content:center;box-shadow:0 0 22px #35d6c077}
.logoReveal .robot-face{width:.48em;height:.35em}
.bot{position:absolute;z-index:4;top:-65%;left:50%;width:132px;height:190px;transform:translateX(-50%);animation:botDrop 1.2s .3s cubic-bezier(.2,.8,.2,1) forwards,botJump .7s 3.5s forwards}
.antenna{position:absolute;top:0;left:63px;width:5px;height:17px;background:#9db9d6}.antenna:after{content:"";position:absolute;top:-7px;left:-4px;width:13px;height:13px;border-radius:50%;background:var(--mint);box-shadow:0 0 14px var(--mint)}
.head{position:absolute;top:17px;left:21px;width:90px;height:68px;border-radius:26px 26px 22px 22px;background:linear-gradient(145deg,#e7f0fa,#819dbb 65%,#536b89);border:2px solid #d8e8fa;box-shadow:inset -7px -7px 12px #263d5c,0 8px 16px #0005}
.visor{position:absolute;left:10px;right:10px;top:14px;height:35px;border-radius:15px;background:#132b48;box-shadow:inset 0 0 12px #000}.eye{position:absolute;top:11px;width:10px;height:10px;border-radius:50%;background:#54baff;box-shadow:0 0 12px #43aaff}.eye.left{left:15px}.eye.right{right:15px}.smile{position:absolute;bottom:5px;left:34px;width:15px;height:7px;border-bottom:2px solid #8edcff;border-radius:50%}
.neck{position:absolute;top:84px;left:57px;width:18px;height:12px;background:#728da9}
.bodybot{position:absolute;top:94px;left:35px;width:64px;height:64px;border-radius:19px;background:linear-gradient(145deg,#d8e6f5,#607d9f);border:2px solid #b7cde2;box-shadow:inset -7px -6px 10px #344e6e}
.core{position:absolute;left:21px;top:17px;width:19px;height:19px;border-radius:50%;background:var(--mint);box-shadow:0 0 18px var(--mint)}
.arm{position:absolute;top:100px;width:17px;height:54px;border-radius:12px;background:linear-gradient(90deg,#607b9a,#d8e6f5);transform-origin:top}.arm.left{left:20px;transform:rotate(25deg)}.arm.right{right:20px;transform:rotate(-25deg)}
.hand{position:absolute;bottom:-8px;left:0;width:21px;height:18px;border-radius:8px;background:#c7d9eb}
.leg{position:absolute;top:151px;width:20px;height:32px;border-radius:9px;background:linear-gradient(90deg,#617c9c,#cbdced)}.leg.left{left:43px}.leg.right{right:43px}.foot{position:absolute;bottom:-4px;left:-5px;width:29px;height:12px;border-radius:9px;background:#829bb7}
@keyframes botDrop{to{top:18%}}@keyframes curtain{to{transform:translateY(110%);opacity:.15}}@keyframes logoIn{to{opacity:1}}@keyframes botJump{to{top:40%;left:50%;transform:translate(-50%,-10%) scale(.42);opacity:0}}
@media(max-width:600px){header{height:58px;padding:0 10px}.brand{font-size:18px}.actions{gap:5px}button{padding:9px 10px;font-size:12px}.msg{max-width:94%}.composer{padding-top:8px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation-duration:.01ms!important;transition-duration:.01ms!important}}
</style>
</head>
<body>
<div id="intro" aria-hidden="true"><div class="stage">
<div class="logoReveal">Ad<span class="letterO"><i class="robot-face"></i></span>ra</div>
<div class="bot"><div class="antenna"></div><div class="head"><div class="visor"><i class="eye left"></i><i class="eye right"></i><i class="smile"></i></div></div><div class="neck"></div><div class="bodybot"><div class="core"></div></div><div class="arm left"><i class="hand"></i></div><div class="arm right"><i class="hand"></i></div><div class="leg left"><i class="foot"></i></div><div class="leg right"><i class="foot"></i></div></div>
<div class="curtain"></div></div></div>
<div class="backdrop" id="backdrop"></div>
<section class="history" id="history"><div class="history-head"><strong>Chat History</strong><button id="closeHistory" aria-label="Close history">×</button></div><div id="historyList"></div></section>
<div class="app">
<header><div class="brand">Ad<span class="o"><i class="robot-face"></i></span>ra AI</div><div class="actions"><button id="historyBtn">History</button><button class="primary" id="newBtn">New Chat</button></div></header>
<main><div class="messages" id="messages"><div class="welcome" id="welcome"><div class="orb">✧</div><h1>Hello! I am <span>Adora</span></h1><h2>Your Smart AI Assistant</h2><p>Ask me anything — I am here to help.</p><div class="chips"><button class="chip" data-prompt="Help me learn something new">✦ Learn</button><button class="chip" data-prompt="Give me ideas for my project">⌕ Explore</button><button class="chip" data-prompt="Help me write some Python code">⌘ Code</button></div></div></div>
<div class="composer"><textarea id="prompt" rows="1" placeholder="Message Adora..."></textarea><button class="primary" id="send">Send</button></div><div class="hint">Adora can make mistakes. Check important information.</div></main>
</div>
<script>
const messagesEl=document.getElementById('messages'),promptEl=document.getElementById('prompt');
let chats=JSON.parse(localStorage.getItem('adora_chats')||'[]'),currentId=null,busy=false;
function save(){localStorage.setItem('adora_chats',JSON.stringify(chats))}
function current(){return chats.find(c=>c.id===currentId)}
function addBubble(role,text){const d=document.createElement('div');d.className='msg '+role;d.textContent=text;messagesEl.appendChild(d);messagesEl.scrollTop=messagesEl.scrollHeight}
function showWelcome(){messagesEl.innerHTML='<div class="welcome" id="welcome"><div class="orb">✧</div><h1>Hello! I am <span>Adora</span></h1><h2>Your Smart AI Assistant</h2><p>Ask me anything — I am here to help.</p><div class="chips"><button class="chip" data-prompt="Help me learn something new">✦ Learn</button><button class="chip" data-prompt="Give me ideas for my project">⌕ Explore</button><button class="chip" data-prompt="Help me write some Python code">⌘ Code</button></div></div>'}
function renderChat(){messagesEl.innerHTML='';const c=current();if(!c||!c.items.length){showWelcome();return}c.items.forEach(m=>addBubble(m.role,m.text))}
function newChat(){currentId=null;renderChat();promptEl.focus();closeHistory()}
function openHistory(){renderHistory();document.getElementById('history').classList.add('open');document.getElementById('backdrop').classList.add('show')}
function closeHistory(){document.getElementById('history').classList.remove('open');document.getElementById('backdrop').classList.remove('show')}
function renderHistory(){const list=document.getElementById('historyList');list.innerHTML='';if(!chats.length){list.textContent='No saved chats yet.';return}chats.slice().reverse().forEach(c=>{const row=document.createElement('div');row.className='history-row';const open=document.createElement('button');open.className='open-chat';open.textContent=c.title||'New conversation';open.onclick=()=>{currentId=c.id;renderChat();closeHistory()};const del=document.createElement('button');del.className='del';del.textContent='Delete';del.onclick=()=>{chats=chats.filter(x=>x.id!==c.id);if(currentId===c.id)currentId=null;save();renderHistory();renderChat()};row.append(open,del);list.append(row)})}
async function send(){const text=promptEl.value.trim();if(!text||busy)return;busy=true;promptEl.value='';let c=current();if(!c){c={id:Date.now().toString(),title:text.slice(0,48),items:[]};chats.push(c);currentId=c.id}c.items.push({role:'user',text});if(document.getElementById('welcome'))messagesEl.innerHTML='';addBubble('user',text);const wait=document.createElement('div');wait.className='msg assistant';wait.textContent='Adora is thinking…';messagesEl.append(wait);save();try{const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,history:c.items.slice(-16)})});const data=await r.json();wait.remove();if(!r.ok)throw new Error(data.error||'Request failed');const answer=data.reply||'I could not generate a response.';addBubble('assistant',answer);c.items.push({role:'assistant',text:answer});save()}catch(e){wait.remove();addBubble('assistant','Sorry, I could not connect: '+e.message)}finally{busy=false;promptEl.focus()}}
document.getElementById('send').onclick=send;document.getElementById('newBtn').onclick=newChat;document.getElementById('historyBtn').onclick=openHistory;document.getElementById('closeHistory').onclick=closeHistory;document.getElementById('backdrop').onclick=closeHistory;
document.addEventListener('click',e=>{const b=e.target.closest('[data-prompt]');if(b){promptEl.value=b.dataset.prompt;send()}});
promptEl.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send()}});
renderHistory();
setTimeout(()=>{const i=document.getElementById('intro');i.style.opacity='0';setTimeout(()=>i.remove(),850)},4700);
if(window.visualViewport){const fit=()=>{document.querySelector('.app').style.height=window.visualViewport.height+'px'};visualViewport.addEventListener('resize',fit);fit()}
</script>
</body></html>"""

@app.get("/")
def home():
    return render_template_string(PAGE)

@app.post("/chat")
def chat():
    if not API_KEY:
        return jsonify(error="GEMINI_API_KEY is not configured on the server."), 500
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    history = data.get("history", [])
    if not message:
        return jsonify(error="Message is empty."), 400
    contents = []
    for item in history[-16:]:
        if not isinstance(item, dict):
            continue
        role = "user" if item.get("role") == "user" else "model"
        text = str(item.get("text", "")).strip()
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})
    if not contents or contents[-1]["role"] != "user" or contents[-1]["parts"][0]["text"] != message:
        contents.append({"role": "user", "parts": [{"text": message}]})
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    try:
        response = requests.post(
            url,
            params={"key": API_KEY},
            json={"contents": contents, "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048}},
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()
        reply = payload["candidates"][0]["content"]["parts"][0]["text"]
        return jsonify(reply=reply)
    except requests.HTTPError:
        detail = "Gemini API request failed."
        try:
            detail = response.json().get("error", {}).get("message", detail)
        except Exception:
            pass
        return jsonify(error=detail), 502
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as exc:
        return jsonify(error=f"Could not get a valid Gemini response: {exc}"), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
