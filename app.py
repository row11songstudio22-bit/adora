import os
from flask import Flask, request, jsonify, render_template_string
import requests

app = Flask(__name__)

SYSTEM_PROMPT = (
    "Your name is Adora, and you were created by Adnan. "
    "Be friendly, helpful, clear, and concise. "
    "Reply in the same language the user uses (English, Hindi, Hinglish, or Urdu)."
)

HTML_PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Adora — by Adnan</title>
  <style>
    body { font-family: system-ui, sans-serif; background:#0f1115; color:#f3f4f6; margin:0; display:flex; flex-direction:column; height:100vh; }
    header { padding:14px 18px; background:#171a21; border-bottom:1px solid #262b36; font-weight:600; }
    #chat { flex:1; overflow-y:auto; padding:16px; display:flex; flex-direction:column; gap:10px; }
    .msg { max-width:80%; padding:10px 14px; border-radius:12px; line-height:1.45; white-space:pre-wrap; }
    .bot { background:#1e2430; align-self:flex-start; }
    .user { background:#2563eb; color:#fff; align-self:flex-end; }
    form { display:flex; gap:8px; padding:12px; background:#171a21; border-top:1px solid #262b36; }
    input { flex:1; padding:12px; border-radius:10px; border:1px solid #303746; background:#0f1115; color:#fff; }
    button { padding:12px 18px; border:0; border-radius:10px; background:#2563eb; color:#fff; font-weight:600; cursor:pointer; }
  </style>
</head>
<body>
  <header>Adora • Created by Adnan</header>
  <div id="chat">
    <div class="msg bot">Hi! I'm Adora, created by Adnan. How can I help you today?</div>
  </div>
  <form id="form">
    <input id="input" placeholder="Type a message..." autocomplete="off" required />
    <button type="submit">Send</button>
  </form>
  <script>
    const form = document.getElementById("form");
    const input = document.getElementById("input");
    const chat = document.getElementById("chat");

    function addMsg(text, cls) {
      const d = document.createElement("div");
      d.className = "msg " + cls;
      d.textContent = text;
      chat.appendChild(d);
      chat.scrollTop = chat.scrollHeight;
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      addMsg(text, "user");
      input.value = "";
      addMsg("Thinking...", "bot");
      const loading = chat.lastChild;

      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text })
        });
        const data = await res.json();
        loading.textContent = data.reply || data.error || "No response";
      } catch {
        loading.textContent = "Network error.";
      }
    });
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
        return jsonify({"error": "Server GEMINI_API_KEY is not set."}), 500

    data = request.get_json(silent=True) or {}
    user_msg = (data.get("message") or "").strip()
    if not user_msg:
        return jsonify({"error": "Empty message."}), 400

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash lite:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": user_msg}]}],
    }

    r = requests.post(
        url,
        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
        json=payload,
        timeout=30,
    )
    if not r.ok:
        return jsonify({"error": f"API error ({r.status_code})."}), 502

    res_json = r.json()
    try:
        reply = res_json["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        reply = "Sorry, I couldn't generate a reply."

    return jsonify({"reply": reply})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port) 
