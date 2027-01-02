import os
import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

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
:root {
  color-scheme: dark;
  --bg:#0b1220; --panel:#142238; --panel2:#192b43;
  --mint:#53e4d0; --cyan:#72caff; --lav:#b8c4ff;
  --text:#eff6ff; --muted:#91a3bd; --line:#ffffff19;
  --danger:#ff91a2;
}
*{box-sizing:border-box}
html,body{margin:0;width:100%;height:100%;background:var(--bg);color:var(--text);
  font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
body{overflow:hidden;background:radial-gradient(ellipse at 50% -20%,#1d3850 0,transparent 48%),var(--bg)}
button,textarea{font:inherit}
button{color:inherit;cursor:pointer;touch-action:manipulation}
button:focus-visible,textarea:focus-visible{outline:2px solid var(--mint);outline-offset:3px}
.app{height:100dvh;min-height:0;display:flex;flex-direction:column}
header{height:64px;flex:none;display:flex;align-items:center;justify-content:space-between;
  padding:0 max(15px,env(safe-area-inset-right)) 0 max(15px,env(safe-area-inset-left));
  border-bottom:1px solid var(--line);background:#0b1220ed;backdrop-filter:blur(14px);z-index:5}
.brand{display:flex;align-items:center;gap:10px;font-size:20px;font-weight:850;letter-spacing:.2px}
.brand-name{background:linear-gradient(100deg,#fff 12%,var(--mint) 82%);background-clip:text;color:transparent}
.brand-mark{width:35px;height:35px;border-radius:12px;display:grid;place-items:center;
  background:linear-gradient(145deg,#284b64,#14253b);border:1px solid #67e8d577;box-shadow:0 0 20px #53e4d022}
.face{width:22px;height:17px;border-radius:7px;background:linear-gradient(145deg,#eff8ff,#8ca9c6);
  position:relative;box-shadow:inset -2px -2px 4px #536b87}
.face:before{content:"";position:absolute;left:4px;top:5px;width:4px;height:4px;border-radius:50%;
  background:#28aaff;box-shadow:10px 0 #28aaff,0 0 7px #28aaff}
.face:after{content:"";position:absolute;left:8px;bottom:2px;width:7px;height:3px;border-bottom:1px solid #315b7b;border-radius:50%}
.actions{display:flex;align-items:center;gap:8px}
.btn{border:1px solid var(--line);background:#17263c;border-radius:12px;padding:10px 13px;
  font-size:13px;font-weight:700;transition:transform .18s,border-color .18s}
.btn:active{transform:scale(.96)}
.btn.primary{background:linear-gradient(135deg,var(--mint),#8be8dc);color:#08201f;border:0;box-shadow:0 5px 18px #53e4d022}
.btn.ghost{background:#142238}
main{flex:1;min-height:0;display:flex;flex-direction:column;width:min(920px,100%);margin:0 auto;padding:0 15px}
.messages{flex:1;min-height:0;overflow-y:auto;padding:23px 2px 16px;scroll-behavior:smooth;overscroll-behavior:contain}
.welcome{min-height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;
  text-align:center;padding:22px 12px}
.welcome-orb{width:88px;height:88px;border-radius:29px;display:grid;place-items:center;position:relative;
  background:radial-gradient(circle at 35% 22%,#466b83,#192c43 68%);border:1px solid #53e4d077;
  box-shadow:0 0 42px #53e4d022,inset 0 0 25px #9bdfff13}
.welcome-orb:before,.welcome-orb:after{content:"";position:absolute;border:1px solid #53e4d055;border-radius:50%;inset:-8px;animation:orbit 9s linear infinite}
.welcome-orb:after{inset:-15px;border-color:#8abaff22;animation-direction:reverse;animation-duration:14s}
.welcome-orb .face{transform:scale(1.65)}
.welcome h1{font-size:clamp(29px,6vw,43px);letter-spacing:-1.4px;margin:24px 0 5px}
.welcome h1 span{background:linear-gradient(90deg,var(--mint),var(--cyan));background-clip:text;color:transparent}
.welcome h2{font-size:13px;color:var(--lav);font-weight:650;letter-spacing:1.8px;text-transform:uppercase;margin:3px 0}
.welcome p{color:var(--muted);max-width:430px;line-height:1.65;font-size:14px}
.chips{display:flex;gap:9px;flex-wrap:wrap;justify-content:center;margin-top:14px}
.chip{background:#15263b;border:1px solid #ffffff19;color:#c7d7ec;border-radius:14px;padding:10px 13px;font-size:12px}
.chip:hover{border-color:#53e4d077}
.msg-wrap{display:flex;flex-direction:column;margin:0 0 15px;max-width:88%}
.msg-wrap.user-wrap{margin-left:auto;align-items:flex-end}
.msg-wrap.assistant-wrap{margin-right:auto;align-items:flex-start}
.msg{padding:13px 15px;border-radius:17px;line-height:1.62;white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}
.user{background:linear-gradient(135deg,#17434a,#1c3b4b);border:1px solid #53e4d044;border-bottom-right-radius:5px}
.assistant{background:linear-gradient(145deg,#182a42,#142238);border:1px solid #ffffff15;border-bottom-left-radius:5px}
.msg-tools{display:flex;align-items:center;gap:7px;margin:6px 3px 0}
.tool-btn{display:inline-flex;align-items:center;gap:6px;border:1px solid #ffffff1c;background:#142238;
  color:#c5d7e9;border-radius:20px;padding:7px 11px;font-size:11px;font-weight:700}
.tool-btn:hover{border-color:#53e4d077;color:#fff}
.composer-area{flex:none;padding:8px 0 max(12px,env(safe-area-inset-bottom));background:linear-gradient(180deg,transparent,#0b1220 18%)}
.composer{display:flex;align-items:flex-end;gap:9px;padding:9px;border:1px solid #ffffff22;border-radius:21px;
  background:linear-gradient(145deg,#17263b,#101d30);box-shadow:0 12px 36px #0003}
#prompt{flex:1;min-width:0;max-height:135px;min-height:44px;resize:none;border:0;background:transparent;
  color:var(--text);padding:11px 5px;line-height:1.45;outline:none;font-size:14px}
#prompt::placeholder{color:#8194ad}
.mic-btn{width:47px;height:47px;flex:none;border-radius:16px;border:1px solid #53e4d088;
  background:radial-gradient(circle at 35% 25%,#28546a,#14283e 75%);display:grid;place-items:center;
  position:relative;box-shadow:0 0 17px #53e4d025;transition:transform .2s,box-shadow .2s}
.mic-btn svg{width:22px;height:22px;stroke:var(--mint);stroke-width:1.9;fill:none;stroke-linecap:round;stroke-linejoin:round}
.mic-btn:active{transform:scale(.94)}
.mic-btn.listening{background:radial-gradient(circle at 35% 25%,#713447,#2c1d35 78%);
  border-color:#ff8292;box-shadow:0 0 22px #ff829255;animation:micPulse 1.1s ease-in-out infinite}
.mic-btn.listening svg{stroke:#ff9aaa}
.mic-btn.listening:after{content:"";position:absolute;inset:-5px;border:1px solid #ff829277;border-radius:19px;animation:ring 1.1s ease-out infinite}
#send{height:47px;min-width:70px;border-radius:15px;padding:0 15px}
.voice-status{min-height:18px;text-align:left;padding:5px 8px 0;color:var(--muted);font-size:11px}
.voice-status.active{color:#ff9aaa}
.hint{text-align:center;color:#71839c;font-size:10px;padding:7px 0 0}
.history{position:fixed;z-index:12;left:0;right:0;top:0;max-height:78dvh;overflow:auto;background:#142238;
  border:1px solid #ffffff20;border-radius:0 0 22px 22px;padding:18px;transform:translateY(-110%);
  transition:transform .38s cubic-bezier(.2,.8,.2,1);box-shadow:0 20px 60px #0009}
.history.open{transform:translateY(0)}
.history-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.history-row{display:flex;align-items:center;gap:8px;padding:9px 0;border-top:1px solid #ffffff12}
.history-row .open-chat{flex:1;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.del{background:#482b36;color:var(--danger);border-color:#ff829244;padding:8px 10px}
.backdrop{position:fixed;inset:0;background:#02071299;z-index:11;opacity:0;pointer-events:none;transition:opacity .3s}
.backdrop.show{opacity:1;pointer-events:auto}
/* Lightweight intro: CSS shapes only, no heavy 3D engine or external assets. */
#intro{position:fixed;inset:0;z-index:30;background:radial-gradient(ellipse at 50% 42%,#203e58,#0b1220 70%);
  display:flex;align-items:center;justify-content:center;overflow:hidden;transition:opacity .85s}
.intro-stars{position:absolute;inset:0;background-image:radial-gradient(#b8d9ff99 1px,transparent 1px),radial-gradient(#53e4d077 1px,transparent 1px);
  background-size:83px 83px,127px 127px;background-position:12px 20px,55px 70px;opacity:.35}
.stage{position:relative;width:min(92vw,560px);height:min(78vh,570px);display:flex;align-items:center;justify-content:center}
.intro-logo{font-size:clamp(55px,14vw,88px);font-weight:900;letter-spacing:-5px;color:#f2f7ff;
  text-shadow:0 0 30px #53e4d055;opacity:0;z-index:1;animation:logoIn .8s 3s forwards}
.intro-logo span{color:var(--mint)}
.intro-logo .logo-o{display:inline-grid;place-items:center;width:.72em;height:.72em;vertical-align:-.01em;
  border:4px solid var(--mint);border-radius:50%;box-shadow:0 0 24px #53e4d088}
.intro-logo .logo-o .face{transform:scale(.9)}
.bot{position:absolute;z-index:4;top:-60%;left:50%;width:132px;height:190px;transform:translateX(-50%);
  animation:botEnter 1.1s .25s cubic-bezier(.18,.8,.2,1) forwards,botHop .65s 3.35s cubic-bezier(.2,.8,.2,1) forwards}
.antenna{position:absolute;top:0;left:63px;width:5px;height:17px;background:#a7c1dc}
.antenna:after{content:"";position:absolute;top:-7px;left:-4px;width:13px;height:13px;border-radius:50%;background:var(--mint);box-shadow:0 0 14px var(--mint)}
.head{position:absolute;top:17px;left:21px;width:90px;height:68px;border-radius:26px 26px 22px 22px;
  background:linear-gradient(145deg,#f1f7ff,#819bb8 65%,#506987);border:2px solid #d8e8fa;
  box-shadow:inset -7px -7px 12px #263d5c,0 8px 16px #0005}
.visor{position:absolute;left:10px;right:10px;top:14px;height:35px;border-radius:15px;background:#102941;box-shadow:inset 0 0 12px #000}
.eye{position:absolute;top:10px;width:10px;height:11px;border-radius:50%;background:#65c7ff;box-shadow:0 0 12px #43aaff}
.eye.left{left:15px}.eye.right{right:15px}
.smile{position:absolute;bottom:5px;left:34px;width:15px;height:7px;border-bottom:2px solid #8edcff;border-radius:50%}
.neck{position:absolute;top:84px;left:57px;width:18px;height:12px;background:#728da9}
.bodybot{position:absolute;top:94px;left:35px;width:64px;height:64px;border-radius:19px;
  background:linear-gradient(145deg,#e6f1fb,#607d9f);border:2px solid #b7cde2;box-shadow:inset -7px -6px 10px #344e6e}
.core{position:absolute;left:21px;top:17px;width:19px;height:19px;border-radius:50%;background:var(--mint);box-shadow:0 0 18px var(--mint)}
.arm{position:absolute;top:100px;width:17px;height:54px;border-radius:12px;background:linear-gradient(90deg,#607b9a,#d8e6f5);
  transform-origin:top;animation:reach .5s 1.65s ease-in-out forwards}
.arm.left{left:20px;transform:rotate(25deg)}.arm.right{right:20px;transform:rotate(-25deg)}
.hand{position:absolute;bottom:-8px;left:0;width:21px;height:18px;border-radius:8px;background:#c7d9eb}
.leg{position:absolute;top:151px;width:20px;height:32px;border-radius:9px;background:linear-gradient(90deg,#617c9c,#cbdced)}
.leg.left{left:43px}.leg.right{right:43px}
.foot{position:absolute;bottom:-4px;left:-5px;width:29px;height:12px;border-radius:9px;background:#829bb7}
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes micPulse{50%{transform:scale(1.05)}}
@keyframes ring{to{transform:scale(1.35);opacity:0}}
@keyframes botEnter{to{top:18%}}
@keyframes reach{to{transform:rotate(65deg)}}
@keyframes curtainReveal{to{transform:translateY(112%);opacity:.08}}
@keyframes logoIn{to{opacity:1}}
@keyframes botHop{to{top:39%;transform:translate(-50%,-10%) scale(.42);opacity:0}}
.curtain{position:absolute;inset:0;z-index:2;background:repeating-linear-gradient(90deg,#ffffff08 0 3px,transparent 3px 35px),
  linear-gradient(110deg,#14243a,#344e6a 48%,#172940);box-shadow:0 12px 38px #0008;
  transform:translateY(0);animation:curtainReveal 1.05s 2.15s cubic-bezier(.7,0,.25,1) forwards}
@media(max-width:600px){
  header{height:58px;padding:0 10px}.brand{font-size:18px}.actions{gap:5px}
  .btn{padding:9px 10px;font-size:12px}.msg-wrap{max-width:96%}
  .composer{gap:7px;padding:7px;border-radius:18px}
  .mic-btn{width:44px;height:44px}#send{min-width:60px;height:44px;padding:0 12px}
}
@media(prefers-reduced-motion:reduce){
  *,*:before,*:after{animation-duration:.01ms!important;transition-duration:.01ms!important;scroll-behavior:auto!important}
}
</style>
</head>
<body>
<div id="intro" aria-hidden="true">
  <div class="intro-stars"></div>
  <div class="stage">
    <div class="intro-logo">Ad<span class="logo-o"><i class="face"></i></span>ra</div>
    <div class="bot">
      <div class="antenna"></div>
      <div class="head"><div class="visor"><i class="eye left"></i><i class="eye right"></i><i class="smile"></i></div></div>
      <div class="neck"></div><div class="bodybot"><div class="core"></div></div>
      <div class="arm left"><i class="hand"></i></div><div class="arm right"><i class="hand"></i></div>
      <div class="leg left"><i class="foot"></i></div><div class="leg right"><i class="foot"></i></div>
    </div>
    <div class="curtain"></div>
  </div>
</div>
<div class="backdrop" id="backdrop"></div>
<section class="history" id="history" aria-label="Chat history">
  <div class="history-head"><strong>Chat History</strong><button class="btn" id="closeHistory" aria-label="Close history">×</button></div>
  <div id="historyList"></div>
</section>
<div class="app">
<header>
  <div class="brand"><span class="brand-mark"><i class="face"></i></span><span class="brand-name">Adora AI</span></div>
  <div class="actions"><button class="btn ghost" id="historyBtn">History</button><button class="btn primary" id="newBtn">＋ New Chat</button></div>
</header>
<main>
  <div class="messages" id="messages">
    <div class="welcome" id="welcome">
      <div class="welcome-orb"><i class="face"></i></div>
      <h1>Hello! I am <span>Adora</span></h1><h2>Your smart AI companion</h2>
      <p>Ask, learn, create and explore. What would you like to do today?</p>
      <div class="chips">
        <button class="chip" data-prompt="Help me learn something new">✦ Learn something</button>
        <button class="chip" data-prompt="Give me ideas for my project">⌕ Explore ideas</button>
        <button class="chip" data-prompt="Help me write some Python code">⌘ Write code</button>
      </div>
    </div>
  </div>
  <div class="composer-area">
    <div class="composer">
      <textarea id="prompt" rows="1" maxlength="12000" aria-label="Message Adora" placeholder="Message Adora..."></textarea>
      <button class="mic-btn" id="micBtn" type="button" aria-label="Start voice typing" title="Voice typing">
        <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="3" width="6" height="12" rx="3"></rect><path d="M5 11v1a7 7 0 0 0 14 0v-1M12 19v3M9 22h6"></path></svg>
      </button>
      <button class="btn primary" id="send">Send</button>
    </div>
    <div class="voice-status" id="voiceStatus" aria-live="polite">Tap the glowing mic to dictate your message.</div>
    <div class="hint">Adora can make mistakes. Check important information.</div>
  </div>
</main>
</div>
<script>
"use strict";
const messagesEl=document.getElementById("messages");
const promptEl=document.getElementById("prompt");
const micBtn=document.getElementById("micBtn");
const voiceStatus=document.getElementById("voiceStatus");
let chats=[],currentId=null,busy=false,recognition=null,listening=false;
let activeUtterance=null;

try {
  const saved=JSON.parse(localStorage.getItem("adora_chats")||"[]");
  chats=Array.isArray(saved)?saved.filter(c=>c&&typeof c==="object"&&Array.isArray(c.items)):[];
} catch (_) { chats=[]; }

function saveChats(){
  try { localStorage.setItem("adora_chats",JSON.stringify(chats)); }
  catch (_) { setVoiceStatus("Browser storage is full. Some chat history may not be saved.",false); }
}
function currentChat(){return chats.find(c=>c.id===currentId);}
function setVoiceStatus(message,active){
  voiceStatus.textContent=message;
  voiceStatus.classList.toggle("active",Boolean(active));
}
function stopSpeaking(){
  if("speechSynthesis" in window) window.speechSynthesis.cancel();
  activeUtterance=null;
}
function speakReply(text,button){
  if(!("speechSynthesis" in window)){
    setVoiceStatus("Speech playback is not supported in this browser.",false);
    return;
  }
  stopSpeaking();
  const utterance=new SpeechSynthesisUtterance(text);
  utterance.lang=/[\u0900-\u097F]/.test(text)?"hi-IN":"en-IN";
  utterance.rate=1;
  utterance.pitch=1;
  activeUtterance=utterance;
  if(button){button.textContent="◼ Stop";button.dataset.speaking="1";}
  utterance.onend=()=>{
    if(button){button.textContent="▶ Listen";delete button.dataset.speaking;}
    activeUtterance=null;
  };
  utterance.onerror=()=>{
    if(button){button.textContent="▶ Listen";delete button.dataset.speaking;}
    activeUtterance=null;
    setVoiceStatus("Could not play this reply. Check browser audio permissions.",false);
  };
  window.speechSynthesis.speak(utterance);
}
function addBubble(role,text){
  const wrap=document.createElement("div");
  wrap.className="msg-wrap "+(role==="user"?"user-wrap":"assistant-wrap");
  const bubble=document.createElement("div");
  bubble.className="msg "+role;
  bubble.textContent=text;
  wrap.appendChild(bubble);
  if(role==="assistant"){
    const tools=document.createElement("div");
    tools.className="msg-tools";
    const listen=document.createElement("button");
    listen.className="tool-btn";
    listen.type="button";
    listen.textContent="▶ Listen";
    listen.setAttribute("aria-label","Listen to Adora's reply");
    listen.onclick=()=>{
      if(listen.dataset.speaking){
        stopSpeaking();listen.textContent="▶ Listen";delete listen.dataset.speaking;
      } else speakReply(text,listen);
    };
    tools.appendChild(listen);
    wrap.appendChild(tools);
  }
  messagesEl.appendChild(wrap);
  messagesEl.scrollTop=messagesEl.scrollHeight;
}
function showWelcome(){
  messagesEl.innerHTML='<div class="welcome" id="welcome"><div class="welcome-orb"><i class="face"></i></div><h1>Hello! I am <span>Adora</span></h1><h2>Your smart AI companion</h2><p>Ask, learn, create and explore. What would you like to do today?</p><div class="chips"><button class="chip" data-prompt="Help me learn something new">✦ Learn something</button><button class="chip" data-prompt="Give me ideas for my project">⌕ Explore ideas</button><button class="chip" data-prompt="Help me write some Python code">⌘ Write code</button></div></div>';
}
function renderChat(){
  messagesEl.innerHTML="";
  const chat=currentChat();
  if(!chat||!chat.items.length){showWelcome();return;}
  chat.items.forEach(item=>{
    if(item&&["user","assistant"].includes(item.role)&&typeof item.text==="string") addBubble(item.role,item.text);
  });
}
function closeHistory(){
  document.getElementById("history").classList.remove("open");
  document.getElementById("backdrop").classList.remove("show");
}
function renderHistory(){
  const list=document.getElementById("historyList");
  list.innerHTML="";
  if(!chats.length){list.textContent="No saved chats yet.";return;}
  chats.slice().reverse().forEach(chat=>{
    const row=document.createElement("div");row.className="history-row";
    const open=document.createElement("button");open.className="btn ghost open-chat";
    open.textContent=chat.title||"New conversation";
    open.onclick=()=>{stopSpeaking();currentId=chat.id;renderChat();closeHistory();};
    const del=document.createElement("button");del.className="btn del";del.textContent="Delete";
    del.onclick=()=>{
      chats=chats.filter(item=>item.id!==chat.id);
      if(currentId===chat.id)currentId=null;
      saveChats();renderHistory();renderChat();
    };
    row.append(open,del);list.appendChild(row);
  });
}
function newChat(){
  stopSpeaking();currentId=null;renderChat();promptEl.focus();closeHistory();
}
async function sendMessage(){
  const text=promptEl.value.trim();
  if(!text||busy)return;
  if(listening&&recognition)recognition.stop();
  stopSpeaking();
  busy=true;promptEl.value="";promptEl.style.height="auto";
  let chat=currentChat();
  if(!chat){
    chat={id:Date.now().toString(),title:text.slice(0,48),items:[]};
    chats.push(chat);currentId=chat.id;
  }
  chat.items.push({role:"user",text});
  if(document.getElementById("welcome"))messagesEl.innerHTML="";
  addBubble("user",text);
  const waitWrap=document.createElement("div");waitWrap.className="msg-wrap assistant-wrap";
  const wait=document.createElement("div");wait.className="msg assistant";wait.textContent="Adora is thinking…";
  waitWrap.appendChild(wait);messagesEl.appendChild(waitWrap);messagesEl.scrollTop=messagesEl.scrollHeight;
  saveChats();
  try{
    const response=await fetch("/chat",{
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({message:text,history:chat.items.slice(-16)})
    });
    let data={};
    try{data=await response.json();}catch(_){throw new Error("The server returned an unreadable response.");}
    waitWrap.remove();
    if(!response.ok)throw new Error(data.error||"Request failed.");
    const answer=String(data.reply||"I could not generate a response.");
    addBubble("assistant",answer);
    chat.items.push({role:"assistant",text:answer});
    saveChats();
  }catch(error){
    waitWrap.remove();
    addBubble("assistant","Sorry, I could not connect: "+error.message);
  }finally{
    busy=false;promptEl.focus();
  }
}
function setupVoiceTyping(){
  const SpeechRecognitionAPI=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SpeechRecognitionAPI){
    micBtn.disabled=true;micBtn.style.opacity=".45";
    micBtn.title="Voice typing is not supported in this browser";
    setVoiceStatus("Voice typing is unavailable in this browser. Try an updated Chrome browser.",false);
    return;
  }
  recognition=new SpeechRecognitionAPI();
  recognition.continuous=true;
  recognition.interimResults=true;
  recognition.lang="hi-IN";
  let finalText="";
  recognition.onstart=()=>{
    listening=true;micBtn.classList.add("listening");
    micBtn.setAttribute("aria-label","Stop voice typing");
    setVoiceStatus("Listening… speak clearly, then tap the mic to finish.",true);
  };
  recognition.onresult=event=>{
    let interim="";
    for(let i=event.resultIndex;i<event.results.length;i++){
      const phrase=event.results[i][0].transcript;
      if(event.results[i].isFinal)finalText+=phrase+" ";
      else interim+=phrase;
    }
    promptEl.value=(promptEl.dataset.beforeVoice||"")+finalText+interim;
    promptEl.style.height="auto";
    promptEl.style.height=Math.min(promptEl.scrollHeight,135)+"px";
  };
  recognition.onerror=event=>{
    const errors={
      "not-allowed":"Microphone permission was blocked. Allow it in browser site settings.",
      "no-speech":"No speech detected. Tap the mic and try again.",
      "audio-capture":"No microphone was found.",
      "network":"Speech recognition needs an internet connection."
    };
    setVoiceStatus(errors[event.error]||"Voice typing stopped: "+event.error,false);
  };
  recognition.onend=()=>{
    listening=false;micBtn.classList.remove("listening");
    micBtn.setAttribute("aria-label","Start voice typing");
    if(voiceStatus.textContent.startsWith("Listening"))
      setVoiceStatus("Voice typing ready. Review your text before sending.",false);
    promptEl.dataset.beforeVoice="";
  };
  micBtn.onclick=()=>{
    if(listening){recognition.stop();return;}
    finalText="";
    promptEl.dataset.beforeVoice=promptEl.value?promptEl.value.trim()+" ":"";
    try{recognition.start();}
    catch(_){setVoiceStatus("Voice typing is starting. Please wait.",false);}
  };
}

document.getElementById("send").addEventListener("click",sendMessage);
document.getElementById("newBtn").addEventListener("click",newChat);
document.getElementById("historyBtn").addEventListener("click",()=>{
  renderHistory();document.getElementById("history").classList.add("open");
  document.getElementById("backdrop").classList.add("show");
});
document.getElementById("closeHistory").addEventListener("click",closeHistory);
document.getElementById("backdrop").addEventListener("click",closeHistory);
document.addEventListener("click",event=>{
  const chip=event.target.closest("[data-prompt]");
  if(chip){promptEl.value=chip.dataset.prompt;sendMessage();}
});
promptEl.addEventListener("keydown",event=>{
  if(event.key==="Enter"&&!event.shiftKey){event.preventDefault();sendMessage();}
});
promptEl.addEventListener("input",()=>{
  promptEl.style.height="auto";
  promptEl.style.height=Math.min(promptEl.scrollHeight,135)+"px";
});
setupVoiceTyping();
renderHistory();
setTimeout(()=>{
  const intro=document.getElementById("intro");
  if(intro){intro.style.opacity="0";setTimeout(()=>intro.remove(),900);}
},4600);
window.addEventListener("beforeunload",stopSpeaking);
</script>
</body>
</html>"""


@app.get("/")
def home():
    return render_template_string(HTML)


@app.get("/healthz")
def healthz():
    return jsonify(status="ok", model=GEMINI_MODEL)


@app.post("/chat")
def chat():
    if not GEMINI_API_KEY:
        return jsonify(error="GEMINI_API_KEY is not configured on the server."), 500

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    history = data.get("history", [])

    if not message:
        return jsonify(error="Message is empty."), 400
    if len(message) > 12000:
        return jsonify(error="Message is too long. Please shorten it."), 413

    contents = []
    if isinstance(history, list):
        for item in history[-16:]:
            if not isinstance(item, dict):
                continue
            role_value = item.get("role")
            if role_value not in ("user", "assistant"):
                continue
            text_value = str(item.get("text", "")).strip()
            if not text_value:
                continue
            role = "user" if role_value == "user" else "model"
            if contents and contents[-1]["role"] == role:
                contents[-1]["parts"][0]["text"] += "\n\n" + text_value
            else:
                contents.append({"role": role, "parts": [{"text": text_value}]})

    if (not contents or contents[-1]["role"] != "user"
            or contents[-1]["parts"][0]["text"] != message):
        contents.append({"role": "user", "parts": [{"text": message}]})

    while contents and contents[0]["role"] != "user":
        contents.pop(0)
    if not contents:
        contents = [{"role": "user", "parts": [{"text": message}]}]

    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent"
    )
    system_instruction = (
        "You are Adora, a helpful, clear, friendly and thoughtful AI assistant. "
        "Respond in the same language the user uses unless they request another language. "
        "Be accurate, explain clearly, and never claim to have performed actions you did not perform."
    )

    try:
        response = requests.post(
            endpoint,
            params={"key": GEMINI_API_KEY},
            json={
                "systemInstruction": {"parts": [{"text": system_instruction}]},
                "contents": contents,
                "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048},
            },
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
        except (ValueError, AttributeError):
            pass
        return jsonify(error=detail), 502
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as exc:
        return jsonify(error=f"Could not get a valid Gemini response: {exc}"), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
