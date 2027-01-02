import os
import requests
from flask import Flask, Response, jsonify, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0b1220">
<title>Adora AI — Your Smart Companion</title>
<style>
:root{color-scheme:dark;--bg:#0b1220;--mint:#53e4d0;--cyan:#72caff;--lav:#b8c4ff;--text:#eff6ff;--muted:#91a3bd;--line:#ffffff19}
*{box-sizing:border-box}
html,body{margin:0;height:100%;overflow:hidden;color:var(--text);background:var(--bg);font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif}
body{background:radial-gradient(ellipse at 50% -20%,#1d3850,transparent 48%),var(--bg)}
button,textarea{font:inherit}
button{color:inherit;cursor:pointer;touch-action:manipulation;transition:transform .18s,border-color .18s}
button:active{transform:scale(.95)}
button:disabled{opacity:.45;cursor:default}
button:focus-visible,textarea:focus-visible{outline:2px solid var(--mint);outline-offset:3px}
.app{height:100dvh;display:flex;flex-direction:column}
header{height:60px;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 12px;border-bottom:1px solid var(--line);background:#0b1220ed}
.brand{display:flex;align-items:center;gap:9px;font-size:19px;font-weight:850}
.brand-mark{width:35px;height:35px;border-radius:12px;display:grid;place-items:center;background:linear-gradient(145deg,#284b64,#14253b);border:1px solid #67e8d577}
.face{display:block;width:22px;height:17px;border-radius:7px;background:linear-gradient(145deg,#eff8ff,#8ca9c6);position:relative}
.face:before{content:"";position:absolute;left:4px;top:5px;width:4px;height:4px;border-radius:50%;background:#28aaff;box-shadow:10px 0 #28aaff;animation:blink 4s infinite}
.face:after{content:"";position:absolute;left:8px;bottom:2px;width:7px;height:3px;border-bottom:1px solid #315b7b;border-radius:50%}
.actions{display:flex;gap:7px}
.btn{border:1px solid var(--line);background:#17263c;border-radius:12px;padding:9px 12px;font-size:12px;font-weight:700}
.primary{background:linear-gradient(135deg,var(--mint),#8be8dc);color:#08201f;border:0}
main{flex:1;min-height:0;display:flex;flex-direction:column;width:min(920px,100%);margin:0 auto;padding:0 12px}
.messages{flex:1;min-height:0;overflow-y:auto;padding:20px 2px;overscroll-behavior:contain}
.welcome{min-height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.orb{width:88px;height:88px;border-radius:29px;display:grid;place-items:center;position:relative;background:radial-gradient(circle at 35% 22%,#466b83,#192c43 68%);border:1px solid #53e4d077;animation:float 4s ease-in-out infinite}
.orb:before,.orb:after{content:"";position:absolute;inset:-10px;border:2px solid transparent;border-top-color:var(--mint);border-radius:50%;animation:orbit 4s linear infinite}
.orb:after{inset:-19px;border-top-color:var(--lav);animation:orbit 7s linear infinite reverse}
.orb .face{transform:scale(1.65)}
.welcome h1{font-size:clamp(29px,6vw,43px);margin:28px 0 5px}
.welcome h1 span{color:var(--mint)}
.welcome h2{font-size:14px;color:var(--lav);margin:3px 0}
.welcome p{color:var(--muted);max-width:420px;line-height:1.6;font-size:14px}
.chips{display:flex;gap:9px;flex-wrap:wrap;justify-content:center}
.chip{background:#15263b;border:1px solid var(--line);border-radius:14px;padding:10px 13px;font-size:12px}
.wrap{display:flex;flex-direction:column;align-items:flex-start;margin:0 0 15px;max-width:94%;animation:msgIn .45s cubic-bezier(.2,1.3,.4,1) both}
.wrap.user{margin-left:auto;align-items:flex-end}
.msg{padding:12px 15px;border-radius:17px 17px 17px 5px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px;background:#172940;border:1px solid var(--line)}
.user .msg{background:linear-gradient(135deg,#17434a,#1c3b4b);border-radius:17px 17px 5px 17px}
.tool{margin:6px 3px 0;border:1px solid var(--line);background:#142238;border-radius:20px;padding:7px 12px;font-size:11px;font-weight:700}
.dots i{display:inline-block;width:7px;height:7px;margin:0 3px;border-radius:50%;background:var(--mint);animation:dot 1s infinite}
.dots i:nth-child(2){animation-delay:.15s}.dots i:nth-child(3){animation-delay:.3s}
.composer-area{flex:none;padding:6px 0 max(10px,env(safe-area-inset-bottom))}
.composer{display:flex;align-items:flex-end;gap:7px;padding:7px;border:1px solid #ffffff22;border-radius:20px;background:#14233a}
.composer:focus-within{border-color:#53e4d088;box-shadow:0 0 22px #53e4d033}
#prompt{flex:1;min-width:0;height:44px;max-height:135px;resize:none;border:0;background:none;color:var(--text);padding:11px 5px;outline:0;font-size:16px}
.mic{width:44px;height:44px;flex:none;border-radius:15px;border:1px solid #53e4d088;background:#1a344a;display:grid;place-items:center;position:relative}
.mic svg{width:22px;height:22px;fill:none;stroke:var(--mint);stroke-width:1.9;stroke-linecap:round}
.mic.listening{background:#4a2638;border-color:#ff8292}
.mic.listening svg{stroke:#ff9aaa}
.mic.listening:after{content:"";position:absolute;inset:-4px;border:2px solid #ff8292;border-radius:18px;animation:ring 1.1s ease-out infinite}
#send{height:44px}
#status{min-height:18px;padding:5px 8px 0;color:var(--muted);font-size:11px}
.hint{text-align:center;color:#71839c;font-size:10px;padding-top:5px}
.history{position:fixed;z-index:12;left:0;right:0;top:0;max-height:78dvh;overflow:auto;background:#142238;border-radius:0 0 22px 22px;padding:18px;transform:translateY(-105%);visibility:hidden;transition:.38s cubic-bezier(.2,.8,.2,1)}
.history.open{transform:none;visibility:visible;box-shadow:0 20px 60px #0009}
.row{display:flex;align-items:center;gap:8px;padding:9px 0;border-top:1px solid var(--line)}
.history-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.open-chat{flex:1;min-width:0;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.del{background:#482b36;color:#ff91a2}
.backdrop{position:fixed;inset:0;background:#02071299;z-index:11;opacity:0;pointer-events:none;transition:opacity .3s}
.backdrop.show{opacity:1;pointer-events:auto}
#fx{position:fixed;inset:0;z-index:40;width:100%;height:100%;background:var(--bg);transition:opacity .7s,transform .7s}
#fx.out{opacity:0;transform:scale(1.12);pointer-events:none}
@keyframes blink{46%,50%{transform:scaleY(1)}48%{transform:scaleY(.15)}}
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes float{50%{transform:translateY(-9px);box-shadow:0 0 55px #53e4d055}}
@keyframes msgIn{from{opacity:0;transform:translateY(14px) scale(.92)}}
@keyframes dot{30%{transform:translateY(-7px)}}
@keyframes ring{to{transform:scale(1.35);opacity:0}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}#fx{display:none}}
</style>
</head>
<body>
<canvas id="fx" aria-hidden="true"></canvas>
<div class="backdrop" id="backdrop"></div>
<section class="history" id="history" aria-label="Chat history">
  <div class="history-head"><strong>Chat History</strong><button class="btn" id="closeHistory" aria-label="Close history">×</button></div>
  <div id="historyList"></div>
</section>
<div class="app">
<header>
  <div class="brand"><span class="brand-mark"><i class="face"></i></span>Adora AI</div>
  <div class="actions"><button class="btn" id="historyBtn">History</button><button class="btn primary" id="newBtn">＋ New Chat</button></div>
</header>
<main>
  <div class="messages" id="messages"></div>
  <div class="composer-area">
    <div class="composer">
      <textarea id="prompt" rows="1" maxlength="12000" aria-label="Message Adora" placeholder="Message Adora..."></textarea>
      <button class="mic" id="micBtn" type="button" aria-label="Start voice typing"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="3" width="6" height="12" rx="3"/><path d="M5 11v1a7 7 0 0 0 14 0v-1M12 19v3M9 22h6"/></svg></button>
      <button class="btn primary" id="send">Send</button>
    </div>
    <div id="status" aria-live="polite">Tap the glowing mic to dictate your message.</div>
    <div class="hint">Adora can make mistakes. Check important information.</div>
  </div>
</main>
</div>
<template id="welcomeTpl"><div class="welcome"><div class="orb"><i class="face"></i></div><h1>Hello! I am <span>Adora</span></h1><h2>Your smart AI companion</h2><p>Ask, learn, create and explore. What would you like to do today?</p><div class="chips"><button class="chip" data-prompt="Help me learn something new">✦ Learn something</button><button class="chip" data-prompt="Give me ideas for my project">⌕ Explore ideas</button><button class="chip" data-prompt="Help me write some Python code">⌘ Write code</button></div></div></template>
<script>
"use strict";
const $=id=>document.getElementById(id);
const messagesEl=$("messages"),promptEl=$("prompt"),micBtn=$("micBtn"),sendBtn=$("send");
let chats=[],currentId=null,busy=false;

try{
  const saved=JSON.parse(localStorage.getItem("adora_chats")||"[]");
  if(Array.isArray(saved))chats=saved.filter(c=>c&&Array.isArray(c.items));
}catch(_){}
function saveChats(){
  try{localStorage.setItem("adora_chats",JSON.stringify(chats));}
  catch(_){setStatus("Browser storage is full. Some history may not be saved.");}
}
function setStatus(text){$("status").textContent=text;}
const currentChat=()=>chats.find(c=>c.id===currentId);
const scrollDown=()=>messagesEl.scrollTo({top:messagesEl.scrollHeight,behavior:"smooth"});
function resize(){promptEl.style.height="44px";promptEl.style.height=Math.min(promptEl.scrollHeight,135)+"px";}

/* Listen: long replies are read in small pieces so the browser does not cut them off */
const canSpeak="speechSynthesis" in window;
let speakingBtn=null,speechRun=0;
function stopSpeaking(){
  speechRun++;
  if(canSpeak)speechSynthesis.cancel();
  if(speakingBtn)speakingBtn.textContent="▶ Listen";
  speakingBtn=null;
}
function speakReply(text,button){
  if(!canSpeak){setStatus("Speech playback is not supported in this browser.");return;}
  stopSpeaking();stopVoice();
  const clean=text.replace(/```[\s\S]*?```/g," code block. ").replace(/[*_#`>|]/g,"");
  const parts=clean.match(/[^.!?।\n]{1,180}[.!?।\n]?/g)||[];
  if(!parts.length)return;
  const lang=/[\u0900-\u097F]/.test(clean)?"hi-IN":"en-IN";
  const voice=speechSynthesis.getVoices().find(v=>v.lang.replace("_","-")===lang);
  const run=speechRun;
  speakingBtn=button;button.textContent="◼ Stop";
  const next=i=>{
    if(run!==speechRun)return;
    if(i>=parts.length){stopSpeaking();return;}
    const u=new SpeechSynthesisUtterance(parts[i]);
    u.lang=lang;if(voice)u.voice=voice;
    u.onend=()=>next(i+1);
    u.onerror=()=>{if(run===speechRun){stopSpeaking();setStatus("Could not play this reply.");}};
    speechSynthesis.speak(u);
  };
  next(0);
}

/* Voice typing: one phrase per session, restarted until the mic is tapped again (avoids repeated words on Android) */
const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition;
let recognition=null,wantVoice=false,baseText="";
function stopVoice(){
  wantVoice=false;
  if(recognition)recognition.abort();
  recognition=null;
  micBtn.classList.remove("listening");
  micBtn.setAttribute("aria-label","Start voice typing");
}
function listenOnce(){
  const rec=new Recognition();
  recognition=rec;
  rec.lang="hi-IN";rec.interimResults=true;rec.continuous=false;
  rec.onresult=e=>{
    if(rec!==recognition)return;
    const heard=Array.from(e.results,r=>r[0].transcript).join("");
    promptEl.value=(baseText+heard).slice(0,12000);resize();
  };
  rec.onerror=e=>{
    if(rec!==recognition||e.error==="no-speech"||e.error==="aborted")return;
    const errors={"not-allowed":"Microphone permission was blocked. Allow it in site settings.","audio-capture":"No microphone was found.","network":"Speech recognition needs an internet connection."};
    stopVoice();setStatus(errors[e.error]||"Voice typing stopped: "+e.error);
  };
  rec.onend=()=>{
    if(rec!==recognition||!wantVoice)return;
    baseText=promptEl.value?promptEl.value.trim()+" ":"";
    try{listenOnce();}catch(_){stopVoice();setStatus("Tap the mic to try again.");}
  };
  rec.start();
}
if(!Recognition){
  micBtn.disabled=true;setStatus("Voice typing is unavailable here. Try updated Chrome.");
}else micBtn.onclick=()=>{
  if(wantVoice){stopVoice();setStatus("Review your text before sending.");return;}
  stopSpeaking();
  baseText=promptEl.value?promptEl.value.trim()+" ":"";
  wantVoice=true;
  try{
    listenOnce();micBtn.classList.add("listening");
    micBtn.setAttribute("aria-label","Stop voice typing");
    setStatus("Listening… tap the mic to finish.");
  }catch(_){stopVoice();setStatus("Could not start the mic. Try again.");}
};

function addBubble(role,text){
  const wrap=document.createElement("div");wrap.className="wrap "+role;
  const bubble=document.createElement("div");bubble.className="msg";bubble.textContent=text;
  wrap.appendChild(bubble);
  if(role==="assistant"){
    const b=document.createElement("button");b.className="tool";b.type="button";b.textContent="▶ Listen";
    b.onclick=()=>speakingBtn===b?stopSpeaking():speakReply(text,b);
    wrap.appendChild(b);
  }
  messagesEl.appendChild(wrap);scrollDown();
  return wrap;
}
function showTyping(){
  const w=document.createElement("div");w.className="wrap assistant";w.id="typing";
  w.innerHTML='<div class="msg dots" aria-label="Adora is thinking"><i></i><i></i><i></i></div>';
  messagesEl.appendChild(w);scrollDown();
}
let pendingId=null;
function renderChat(){
  stopSpeaking();messagesEl.innerHTML="";
  const chat=currentChat();
  if(!chat){messagesEl.appendChild($("welcomeTpl").content.cloneNode(true));return;}
  chat.items.forEach(m=>{if(m&&typeof m.text==="string")addBubble(m.role==="user"?"user":"assistant",m.text);});
  if(pendingId===chat.id)showTyping();
}
function toggleHistory(open){
  $("history").classList.toggle("open",open);
  $("backdrop").classList.toggle("show",open);
}
function renderHistory(){
  const list=$("historyList");list.innerHTML="";
  if(!chats.length){list.textContent="No saved chats yet.";return;}
  chats.slice().reverse().forEach(chat=>{
    const row=document.createElement("div");row.className="row";
    const open=document.createElement("button");open.className="btn open-chat";open.textContent=chat.title||"New conversation";
    open.onclick=()=>{stopVoice();currentId=chat.id;renderChat();toggleHistory(false);};
    const del=document.createElement("button");del.className="btn del";del.textContent="Delete";
    del.onclick=()=>{
      chats=chats.filter(c=>c.id!==chat.id);saveChats();
      if(currentId===chat.id){currentId=null;renderChat();}
      renderHistory();
    };
    row.append(open,del);list.appendChild(row);
  });
}
async function sendMessage(){
  const text=promptEl.value.trim();
  if(!text||busy)return;
  stopVoice();stopSpeaking();
  busy=true;sendBtn.disabled=true;promptEl.value="";resize();
  let chat=currentChat();
  if(!chat){chat={id:Date.now().toString(),title:text.slice(0,48),items:[]};chats.push(chat);currentId=chat.id;messagesEl.innerHTML="";}
  const history=chat.items.slice(-16);
  chat.items.push({role:"user",text});saveChats();
  addBubble("user",text);
  pendingId=chat.id;showTyping();
  let answer="",failed="";
  try{
    const res=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text,history})});
    const data=await res.json().catch(()=>({error:"The server returned an unreadable response."}));
    if(!res.ok||!data.reply)throw new Error(data.error||"Request failed.");
    answer=String(data.reply);
    chat.items.push({role:"assistant",text:answer});saveChats();
  }catch(err){failed="Sorry, I could not connect: "+err.message;}
  pendingId=null;busy=false;sendBtn.disabled=false;
  if(currentId===chat.id){const t=$("typing");if(t)t.remove();addBubble("assistant",answer||failed);}
}

sendBtn.onclick=sendMessage;
$("newBtn").onclick=()=>{stopVoice();currentId=null;renderChat();toggleHistory(false);promptEl.focus();};
$("historyBtn").onclick=()=>{renderHistory();toggleHistory(true);};
$("closeHistory").onclick=$("backdrop").onclick=()=>toggleHistory(false);
messagesEl.addEventListener("click",e=>{
  const chip=e.target.closest("[data-prompt]");
  if(chip&&!busy){promptEl.value=chip.dataset.prompt;sendMessage();}
});
promptEl.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey&&!e.isComposing){e.preventDefault();sendMessage();}});
promptEl.addEventListener("input",resize);
window.addEventListener("beforeunload",stopSpeaking);
renderChat();

/* Intro: particles swirl into "Adora", shockwave, burst. Tap to skip. */
(()=>{
  const cv=$("fx");
  if(matchMedia("(prefers-reduced-motion: reduce)").matches){cv.remove();return;}
  const ctx=cv.getContext("2d"),W=innerWidth,H=innerHeight,d=Math.min(devicePixelRatio||1,2);
  cv.width=W*d;cv.height=H*d;ctx.scale(d,d);
  const off=document.createElement("canvas");off.width=W;off.height=H;
  const o=off.getContext("2d"),size=Math.min(W*.27,150);
  o.font="900 "+size+"px system-ui,sans-serif";o.textAlign="center";o.textBaseline="middle";o.fillStyle="#fff";
  o.fillText("Adora",W/2,H/2);
  const px=o.getImageData(0,0,W,H).data,dots=[],gap=W<600?4:5,colors=["#53e4d0","#72caff","#b8c4ff"];
  for(let y=0;y<H;y+=gap)for(let x=0;x<W;x+=gap){
    if(px[(y*W+x)*4+3]<128)continue;
    dots.push({x,y,a:Math.random()*6.283,r:Math.max(W,H)*(.35+Math.random()*.5),delay:Math.random()*.45,
      c:colors[Math.max(0,Math.min(2,Math.floor((x-W/2+size*1.4)/(size*.94))))]});
  }
  const ease=t=>1-Math.pow(1-t,4);
  let start=null,done=false;
  const finish=()=>{if(done)return;done=true;cv.classList.add("out");setTimeout(()=>cv.remove(),750);};
  cv.onclick=finish;
  setTimeout(finish,4200);
  function frame(now){
    if(!cv.isConnected)return;
    if(start===null)start=now;
    const t=(now-start)/1000,cx=W/2,cy=H/2,burst=Math.max(0,t-2.9),w=(t-2)/.8;
    ctx.globalCompositeOperation="source-over";ctx.fillStyle="rgba(11,18,32,.34)";ctx.fillRect(0,0,W,H);
    ctx.globalCompositeOperation="lighter";
    for(const p of dots){
      const k=ease(Math.min(1,Math.max(0,(t-p.delay)/1.7))),angle=p.a+(1-k)*4,rad=p.r*(1-k);
      let x=p.x+Math.cos(angle)*rad,y=p.y+Math.sin(angle)*rad;
      if(burst){x+=(p.x-cx)*burst*burst*9;y+=(p.y-cy)*burst*burst*9+Math.sin(p.a)*burst*120;}
      ctx.fillStyle=p.c;ctx.fillRect(x,y,2.4,2.4);
    }
    if(w>0&&w<1){
      ctx.strokeStyle="rgba(114,202,255,"+(1-w)+")";ctx.lineWidth=3*(1-w);
      ctx.beginPath();ctx.arc(cx,cy,ease(w)*Math.max(W,H)*.6,0,6.283);ctx.stroke();
    }
    if(t>3.3)finish();
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
</script>
</body>
</html>"""


@app.get("/")
def home():
    return Response(HTML, mimetype="text/html")


@app.get("/healthz")
def healthz():
    return jsonify(status="ok", model=GEMINI_MODEL)


@app.post("/chat")
def chat():
    if not GEMINI_API_KEY:
        return jsonify(error="GEMINI_API_KEY is not configured on the server."), 500

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    message = str(data.get("message", "")).strip()
    history = data.get("history", [])

    if not message:
        return jsonify(error="Message is empty."), 400
    if len(message) > 12000:
        return jsonify(error="Message is too long. Please shorten it."), 413

    items = history[-16:] if isinstance(history, list) else []
    items = items + [{"role": "user", "text": message}]
    contents = []
    for item in items:
        if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"):
            continue
        text = str(item.get("text", "")).strip()
        if not text:
            continue
        role = "user" if item["role"] == "user" else "model"
        if contents and contents[-1]["role"] == role:
            contents[-1]["parts"][0]["text"] += "\n\n" + text
        elif contents or role == "user":
            contents.append({"role": role, "parts": [{"text": text}]})

    system_instruction = (
        "You are Adora, a helpful, clear, friendly and thoughtful AI assistant. "
        "Respond in the same language the user uses unless they request another language. "
        "Be accurate, explain clearly, and never claim to have performed actions you did not perform."
    )

    try:
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
            headers={"x-goog-api-key": GEMINI_API_KEY},
            json={
                "systemInstruction": {"parts": [{"text": system_instruction}]},
                "contents": contents,
                "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048},
            },
            timeout=60,
        )
        if not response.ok:
            try:
                detail = response.json()["error"]["message"]
            except (ValueError, KeyError, TypeError):
                detail = "Gemini API request failed."
            return jsonify(error=detail), 502
        parts = response.json()["candidates"][0]["content"]["parts"]
        reply = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        if not reply:
            return jsonify(error="Gemini returned an empty reply."), 502
        return jsonify(reply=reply)
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError, AttributeError):
        app.logger.exception("Gemini request failed")
        return jsonify(error="Could not get a valid Gemini response. Please try again."), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
