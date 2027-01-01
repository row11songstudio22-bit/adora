import os
import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent"
)
SYSTEM_PROMPT = (
    "Your name is Adora, created by Adnan. Be friendly, helpful, clear, and concise. "
    "Reply in the same language the user uses (English, Hindi, Hinglish, or Urdu). "
    "Use the conversation history when relevant. Do not claim to have feelings; "
    "your on-screen expressions are visual reactions only."
)

HTML_PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#101827">
<title>Adora AI</title>
<style>
:root{--bg:#101827;--panel:#152238;--card:#1a2942;--mint:#35d6c0;--peri:#a9b8ff;--coral:#ff897a;--text:#f4f7ff;--muted:#aab7cf;--vh:100dvh}
*{box-sizing:border-box}html,body{width:100%;height:100%;margin:0}
body{background:radial-gradient(ellipse at 75% 10%,#1a2b50 0,transparent 40%),var(--bg);color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;overflow:hidden}
button,input{font:inherit}button{border:0;border-radius:12px;padding:11px 14px;font-weight:700;cursor:pointer}button:disabled{opacity:.55;cursor:not-allowed}
.primary{background:var(--mint);color:#09252a;box-shadow:0 0 18px #35d6c044}.ghost{background:#1b2a43;color:var(--text);border:1px solid #354768}.close{background:var(--mint);color:#09252a;border-radius:50%;width:40px;height:40px;padding:0;font-size:22px}
.app{height:var(--vh);min-height:0;display:flex;flex-direction:column}header{height:66px;min-height:66px;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:0 20px;border-bottom:1px solid #273954;background:#101827;z-index:2}
.brand{display:flex;align-items:center;gap:8px;font-size:21px;font-weight:850;white-space:nowrap}.brand-ai{color:var(--mint)}.actions{display:flex;gap:9px;align-items:center}
.layout{flex:1;min-height:0;display:flex}.sidebar{width:215px;flex-shrink:0;background:#0c1525;border-right:1px solid #263a59;padding:18px 13px;display:flex;flex-direction:column;gap:12px}.side-logo{font-size:25px;text-align:center;margin:12px 0 22px;font-weight:850}.side-logo span{color:var(--mint)}.nav{width:100%;text-align:left;background:#17243a;color:var(--text);padding:13px;border:1px solid #263957}.nav.active{background:var(--mint);color:#09252a}.small{margin-top:auto;color:var(--muted);font-size:12px;text-align:center;padding:12px}
.main{position:relative;flex:1;min-width:0;min-height:0;display:flex;flex-direction:column}.history{position:absolute;z-index:8;top:0;left:14px;right:14px;transform:translateY(-110%);opacity:0;visibility:hidden;pointer-events:none;transition:transform .32s ease,opacity .25s ease,visibility .25s;background:#111d32f7;border:1px solid var(--mint);border-top:0;border-radius:0 0 20px 20px;box-shadow:0 14px 40px #0008;padding:16px;max-height:min(68%,520px);overflow:auto}.history.open{transform:translateY(0);opacity:1;visibility:visible;pointer-events:auto}.history-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}.history-head h2{margin:0;font-size:19px}.history-list{display:flex;flex-direction:column;gap:8px}.history-row{display:flex;align-items:center;gap:8px;background:var(--card);border:1px solid #2b4163;border-radius:12px;padding:7px}.history-open{flex:1;min-width:0;text-align:left;background:transparent;color:var(--text);padding:9px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.delete{background:transparent;color:var(--coral);padding:9px}.empty{color:var(--muted);padding:18px;text-align:center}
.chat{flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;padding:26px max(18px,5vw);display:flex;flex-direction:column;gap:14px;scrollbar-color:#38516f transparent}.welcome{margin:auto;text-align:center;max-width:680px}.welcome h1{font-size:clamp(28px,5vw,44px);margin:8px}.welcome h1 span{color:var(--mint)}.welcome h2{font-size:19px}.welcome p{color:var(--muted)}.chips{display:flex;flex-wrap:wrap;justify-content:center;gap:9px;margin-top:22px}.chip{background:var(--card);color:var(--peri);border:1px solid #34496b}
.msg{max-width:82%;padding:12px 16px;border-radius:16px;white-space:pre-wrap;line-height:1.5;overflow-wrap:anywhere}.bot{align-self:flex-start;background:var(--card);border:1px solid #2b4163}.user{align-self:flex-end;background:var(--peri);color:#101827}
.composer-wrap{flex-shrink:0;padding:11px 22px max(14px,env(safe-area-inset-bottom));background:linear-gradient(transparent,#101827 25%)}.composer{display:flex;gap:9px;padding:8px;border:1px solid var(--mint);border-radius:18px;background:#111d32;box-shadow:0 0 20px #35d6c022}.composer input{flex:1;min-width:0;background:transparent;border:0;outline:0;color:var(--text);padding:12px;font-size:16px}.composer input::placeholder{color:#8e9bb6}.composer button{min-width:48px}
/* Small expressive robot face, reused in the wordmark and chat identity. */
.robot-face{--mouth:smile;position:relative;width:34px;height:29px;display:inline-flex;align-items:center;justify-content:center;vertical-align:middle;border:2px solid #9defff;border-radius:12px;background:linear-gradient(145deg,#263f67,#07152d);box-shadow:0 0 10px #35cfff99,inset 0 0 8px #35cfff33;flex:0 0 auto}.robot-face:before,.robot-face:after{content:"";position:absolute;top:9px;width:5px;height:7px;border-radius:5px;background:#48e7ff;box-shadow:0 0 7px #48e7ff}.robot-face:before{left:7px}.robot-face:after{right:7px}.robot-mouth{position:absolute;bottom:4px;width:10px;height:5px;border-bottom:2px solid #8fffee;border-radius:0 0 10px 10px}.robot-face[data-mood="sad"] .robot-mouth{width:9px;height:5px;border-bottom:0;border-top:2px solid #a9b8ff;border-radius:10px 10px 0 0;bottom:5px}.robot-face[data-mood="excited"] .robot-mouth{width:8px;height:8px;border:2px solid #8fffee;border-radius:50%;bottom:2px}.robot-face[data-mood="neutral"] .robot-mouth{width:9px;height:0;border:0;border-top:2px solid #8fffee;border-radius:0;bottom:7px}
.brand .robot-face{width:31px;height:27px}.brand .robot-face:before,.brand .robot-face:after{top:8px}.brand .robot-face:before{left:6px}.brand .robot-face:after{right:6px}
/* Intro: the robot pulls down a glowing curtain, then becomes the O in Adora. */
.intro{position:fixed;inset:0;z-index:30;overflow:hidden;background:radial-gradient(ellipse at 50% 35%,#203b69 0,#101827 52%,#070d19 100%);display:flex;align-items:center;justify-content:center;animation:introFade .55s ease 2.85s forwards}.intro.hidden{display:none}.intro-curtain{position:absolute;inset:0;background:linear-gradient(160deg,#172b4c,#101827 65%,#0b1528);border-bottom:2px solid #35d6c0;box-shadow:0 14px 55px #35d6c044;transform:translateY(-102%);animation:curtainDrop .95s cubic-bezier(.2,.8,.2,1) .7s forwards}.intro-robot{position:absolute;top:-105px;left:50%;transform:translateX(-50%);z-index:2;display:flex;align-items:center;flex-direction:column;animation:robotDrop .65s ease .15s forwards,robotLift .7s ease 1.05s forwards}.robot-head{width:112px;height:91px;border:5px solid #b8eaff;border-radius:34px 34px 29px 29px;background:linear-gradient(145deg,#29466e,#09162d 70%);box-shadow:0 0 24px #39d9ff99,inset 0 0 16px #47dfff33;position:relative}.robot-head:before,.robot-head:after{content:"";position:absolute;top:32px;width:12px;height:16px;border-radius:50%;background:#4ceaff;box-shadow:0 0 14px #4ceaff}.robot-head:before{left:23px}.robot-head:after{right:23px}.robot-smile{position:absolute;left:50%;bottom:19px;transform:translateX(-50%);width:24px;height:12px;border-bottom:3px solid #9affee;border-radius:0 0 20px 20px}.robot-antenna{position:absolute;top:-20px;left:50%;height:17px;width:3px;background:#8beaff}.robot-antenna:after{content:"";position:absolute;top:-7px;left:-5px;width:12px;height:12px;border-radius:50%;background:#5ceaff;box-shadow:0 0 14px #5ceaff}.robot-hands{display:flex;gap:73px;margin-top:-4px}.robot-hands i{display:block;width:22px;height:20px;border-radius:8px;background:#b8eaff;box-shadow:0 0 12px #35d6c0}.intro-title{position:relative;z-index:3;display:flex;align-items:center;gap:0;font-size:clamp(38px,9vw,66px);font-weight:900;letter-spacing:-2px;opacity:0;transform:translateY(16px);animation:titleIn .65s ease 1.55s forwards}.intro-title .ai{color:var(--mint)}.intro-title .robot-face{width:clamp(37px,8vw,58px);height:clamp(34px,7vw,50px);border-radius:17px;margin:0 1px}.intro-sub{position:absolute;top:calc(50% + 64px);z-index:3;color:var(--muted);font-size:14px;opacity:0;animation:titleIn .5s ease 2.05s forwards}.intro-glow{position:absolute;bottom:12%;width:55vw;height:2px;background:var(--mint);box-shadow:0 0 24px 5px #35d6c066;opacity:0;animation:glowIn .6s ease 1.8s forwards}
@keyframes robotDrop{to{top:8%}}@keyframes robotLift{to{top:-120px;opacity:0}}@keyframes curtainDrop{to{transform:translateY(0)}}@keyframes titleIn{to{opacity:1;transform:translateY(0)}}@keyframes glowIn{to{opacity:1}}@keyframes introFade{to{opacity:0;visibility:hidden;pointer-events:none}}
@media(max-width:650px){header{height:60px;min-height:60px;padding:0 10px}.brand{font-size:18px;gap:5px}.brand .robot-face{width:28px;height:25px}.actions{gap:5px}.actions button{padding:9px 10px;font-size:12px}.sidebar{display:none}.chat{padding:18px 12px}.composer-wrap{padding:8px 10px max(10px,env(safe-area-inset-bottom))}.history{left:6px;right:6px}.msg{max-width:94%}.intro-sub{top:calc(50% + 55px)}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
</style>
</head>
<body>
<div class="intro" id="intro" aria-hidden="true">
  <div class="intro-curtain"></div>
  <div class="intro-robot"><div class="robot-head"><i class="robot-antenna"></i><i class="robot-smile"></i></div><div class="robot-hands"><i></i><i></i></div></div>
  <div class="intro-title">Ad<span class="robot-face" data-mood="happy"><i class="robot-mouth"></i></span>ra <span class="ai">AI</span></div>
  <div class="intro-sub">Your Smart AI Assistant</div><div class="intro-glow"></div>
</div>
<div class="app" id="app">
<header>
  <div class="brand">Ad<span class="robot-face" id="brandFace" data-mood="happy"><i class="robot-mouth"></i></span>ra <span class="brand-ai">AI</span></div>
  <div class="actions"><button class="ghost" id="historyBtn" type="button">◷ History</button><button class="primary" id="newBtn" type="button">＋ New Chat</button></div>
</header>
<div class="layout">
  <aside class="sidebar"><div class="side-logo">Ad<span>ora AI</span></div><button class="nav active" type="button">⌂　Chat</button><button class="nav" id="sideHistory" type="button">◷　History</button><div class="small">Powered by Gemini<br><br><span style="color:var(--mint)">● Online</span></div></aside>
  <main class="main">
    <section class="history" id="historyPanel" aria-label="Chat history" aria-hidden="true"><div class="history-head"><h2>◷ Chat History</h2><button class="close" id="closeHistory" type="button" aria-label="Close history">×</button></div><div class="history-list" id="historyList"></div></section>
    <div class="chat" id="chat" aria-live="polite"><div class="welcome" id="welcome"><h1>Hello! I'm <span>Adora</span></h1><h2>Your Smart AI Assistant</h2><p>Ask me anything — I'm here to help.</p><div class="chips"><button class="chip" data-prompt="Help me learn something new" type="button">✦ Learn</button><button class="chip" data-prompt="Give me ideas for my project" type="button">⌕ Explore</button><button class="chip" data-prompt="Help me write some Python code" type="button">⌘ Code</button></div></div></div>
    <div class="composer-wrap"><form class="composer" id="form"><input id="input" placeholder="Message Adora…" autocomplete="off" maxlength="12000" required><button class="primary" id="sendBtn" type="submit" aria-label="Send message">➤</button></form></div>
  </main>
</div>
</div>
<script>
"use strict";
const chatEl=document.getElementById("chat"), input=document.getElementById("input");
const panel=document.getElementById("historyPanel"), list=document.getElementById("historyList");
const brandFace=document.getElementById("brandFace"), sendBtn=document.getElementById("sendBtn");
const STORAGE_KEY="adora_chats_v2";
let chats=[],activeChatId=null,busy=false;

function updateViewport(){
  const vv=window.visualViewport;
  const height=vv?vv.height:window.innerHeight;
  document.documentElement.style.setProperty("--vh",Math.max(320,height)+"px");
  if(document.activeElement===input){requestAnimationFrame(()=>{chatEl.scrollTop=chatEl.scrollHeight;});}
}
if(window.visualViewport){window.visualViewport.addEventListener("resize",updateViewport);window.visualViewport.addEventListener("scroll",updateViewport);}
window.addEventListener("resize",updateViewport);updateViewport();

function makeId(){return (window.crypto&&typeof window.crypto.randomUUID==="function")?window.crypto.randomUUID():"chat-"+Date.now()+"-"+Math.random().toString(16).slice(2);}
function loadSavedChats(){
  try{const saved=JSON.parse(localStorage.getItem(STORAGE_KEY)||"[]");chats=Array.isArray(saved)?saved.filter(c=>c&&typeof c.id==="string"&&Array.isArray(c.messages)).map(c=>({...c,messages:c.messages.filter(m=>m&&["user","assistant"].includes(m.role)&&typeof m.content==="string")})):[];}
  catch(e){chats=[];}
}
function saveChats(){try{localStorage.setItem(STORAGE_KEY,JSON.stringify(chats));}catch(e){console.warn("Could not save chat history",e);}}
function currentChat(){return chats.find(c=>c.id===activeChatId)||null;}
function setMood(mood){brandFace.dataset.mood=mood;document.querySelectorAll(".intro-title .robot-face").forEach(face=>face.dataset.mood=mood);}
function detectMood(text){
  const s=String(text||"").toLowerCase();
  const excited=/(wow|yay|awesome|amazing|fantastic|शानदार|वाह|मज़ा|मजा|बहुत अच्छा|कमाल|🥳|🎉|😍|🤩|😄)/u;
  const sad=/(sorry|sad|upset|angry|hate|bad|गलत|दुखी|नाराज़|नाराज|परेशान|बुरा|माफ़|माफ|😢|😭|😞|😠|😡)/u;
  const happy=/(happy|good|great|thanks|thank you|खुश|अच्छा|धन्यवाद|शुक्रिया|बढ़िया|🙂|😊|😁|❤️|💚)/u;
  if(excited.test(s))return "excited";if(sad.test(s))return "sad";if(happy.test(s))return "happy";return "neutral";
}
function showHistory(open){panel.classList.toggle("open",open);panel.setAttribute("aria-hidden",String(!open));if(open)renderHistory();}
function showWelcome(){chatEl.innerHTML='<div class="welcome" id="welcome"><h1>Hello! I\'m <span>Adora</span></h1><h2>Your Smart AI Assistant</h2><p>Ask me anything — I\'m here to help.</p><div class="chips"><button class="chip" data-prompt="Help me learn something new" type="button">✦ Learn</button><button class="chip" data-prompt="Give me ideas for my project" type="button">⌕ Explore</button><button class="chip" data-prompt="Help me write some Python code" type="button">⌘ Code</button></div></div>';bindPromptButtons();setMood("happy");}
function addMessage(text,role){document.getElementById("welcome")?.remove();const el=document.createElement("div");el.className="msg "+(role==="assistant"?"bot":"user");el.textContent=text;chatEl.appendChild(el);chatEl.scrollTop=chatEl.scrollHeight;return el;}
function renderActiveChat(){const c=currentChat();if(!c){showWelcome();return;}chatEl.innerHTML="";c.messages.forEach(m=>addMessage(m.content,m.role));const last=c.messages[c.messages.length-1];setMood(last?detectMood(last.content):"happy");chatEl.scrollTop=chatEl.scrollHeight;}
function newChat(){activeChatId=null;showWelcome();showHistory(false);input.focus();}
function renderHistory(){list.innerHTML="";const sorted=[...chats].sort((a,b)=>(b.updatedAt||0)-(a.updatedAt||0));if(!sorted.length){list.innerHTML='<div class="empty">No saved chats yet.</div>';return;}sorted.forEach(c=>{const row=document.createElement("div");row.className="history-row";const open=document.createElement("button");open.className="history-open";open.type="button";open.textContent=c.title||"New conversation";open.onclick=()=>{activeChatId=c.id;renderActiveChat();showHistory(false);};const del=document.createElement("button");del.className="delete";del.type="button";del.textContent="Delete";del.onclick=()=>{if(!window.confirm("Delete this conversation?"))return;chats=chats.filter(item=>item.id!==c.id);if(activeChatId===c.id){activeChatId=null;showWelcome();}saveChats();renderHistory();};row.append(open,del);list.append(row);});}
function bindPromptButtons(){document.querySelectorAll("[data-prompt]").forEach(b=>{b.onclick=()=>{input.value=b.dataset.prompt;input.focus();};});}

document.getElementById("historyBtn").addEventListener("click",()=>showHistory(!panel.classList.contains("open")));
document.getElementById("sideHistory").addEventListener("click",()=>showHistory(!panel.classList.contains("open")));
document.getElementById("closeHistory").addEventListener("click",()=>showHistory(false));
document.getElementById("newBtn").addEventListener("click",newChat);
bindPromptButtons();

document.getElementById("form").addEventListener("submit",async event=>{
  event.preventDefault();if(busy)return;const message=input.value.trim();if(!message)return;
  busy=true;sendBtn.disabled=true;input.value="";setMood(detectMood(message));
  let c=currentChat();if(!c){c={id:makeId(),title:message.slice(0,55)+(message.length>55?"…":""),messages:[],updatedAt:Date.now()};chats.push(c);activeChatId=c.id;}
  c.messages.push({role:"user",content:message});c.updatedAt=Date.now();saveChats();addMessage(message,"user");const pending=addMessage("Adora is thinking…","assistant");
  try{
    const history=c.messages.slice(-20).map(m=>({role:m.role,content:m.content}));
    const response=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({messages:history})});
    let data;try{data=await response.json();}catch(_){throw new Error("Server returned an unreadable response.");}
    if(!response.ok)throw new Error(data.error||"Request failed. Please try again.");
    if(typeof data.reply!=="string"||!data.reply.trim())throw new Error("Adora received an empty reply. Please try again.");
    pending.textContent=data.reply;c.messages.push({role:"assistant",content:data.reply});c.updatedAt=Date.now();saveChats();const replyMood=detectMood(data.reply);setMood(replyMood==="neutral"?detectMood(message):replyMood);
  }catch(err){pending.textContent="Sorry, something went wrong: "+(err.message||"Please try again.");c.messages.pop();saveChats();setMood("sad");}
  finally{busy=false;sendBtn.disabled=false;input.focus();updateViewport();}
});

loadSavedChats();
// Play the short intro on each fresh page load; reduced-motion users get a quick fade.
window.addEventListener("load",()=>{const intro=document.getElementById("intro");window.setTimeout(()=>{intro.classList.add("hidden");},3500);});
</script>
</body>
</html>"""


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
        role, content = item.get("role"), item.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            return jsonify({"error": "Invalid message format."}), 400
        content = content.strip()
        if not content or len(content) > 12000:
            return jsonify({"error": "Message is empty or too long."}), 400
        contents.append({"role": "model" if role == "assistant" else "user", "parts": [{"text": content}]})

    if contents[-1]["role"] != "user":
        return jsonify({"error": "The latest message must be from the user."}), 400

    try:
        response = requests.post(
            GEMINI_URL,
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json={"system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]}, "contents": contents},
            timeout=(10, 45),
        )
        if not response.ok:
            # Do not expose provider response bodies or secrets to the browser.
            return jsonify({"error": f"Gemini API returned status {response.status_code}. Please check the model and API configuration."}), 502
        result = response.json()
        candidates = result.get("candidates") or []
        if not candidates:
            return jsonify({"error": "Gemini did not return a response. Please try again."}), 502
        parts = (candidates[0].get("content") or {}).get("parts") or []
        reply = "".join(part.get("text", "") for part in parts if isinstance(part, dict)).strip()
        if not reply:
            return jsonify({"error": "Gemini returned an empty response. Please try again."}), 502
    except requests.Timeout:
        return jsonify({"error": "Gemini took too long to respond. Please try again."}), 504
    except requests.RequestException:
        return jsonify({"error": "Could not connect to Gemini. Please try again."}), 502
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Gemini returned an unexpected response."}), 502

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
