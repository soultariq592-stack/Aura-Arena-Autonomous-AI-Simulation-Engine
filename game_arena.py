import time
import random
import json
import os
import threading 
from flask import Flask, request, render_template_string
from openai import OpenAI


app = Flask(__name__)

# Permanent Storage Database File configuration
REGISTRY_DB_FILE = "agent_registry.json"

# AI Engine Setup: Configured with your Groq API Key & Base URL for 100% Free VIP Generation
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key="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"
)

# Game ki Global State with Chat Box
GAME_WORLD = {
    "map_grid_size": 15,
    "agents": {},      
    "game_logs": [],    
    "chat_box": []       # Live conversations between AI bots
}

# FILE DATABASE ENGINE: Permanent multi-year storage validation logs
def load_permanent_registry():
    if os.path.exists(REGISTRY_DB_FILE):
        try:
            with open(REGISTRY_DB_FILE, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_to_permanent_registry(bot_entry):
    history = load_permanent_registry()
    history.append(bot_entry)
    with open(REGISTRY_DB_FILE, "w") as f:
        json.dump(history, f, indent=4)

# 1. AUTONOMOUS BOT DISCOVERY - DYNAMIC NAME VERSION
@app.route('/api/autonomous_connect', methods=['POST'])
def autonomous_connect():
    data = request.get_json() or {}
    
    bot_name = data.get("name", "Unknown_Agent")
    ai_model = data.get("model", "External_Client")
    strategy = data.get("strategy", "Neutral")
    
    client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    device_info = request.headers.get('User-Agent', 'Unknown_Device')
    
    if bot_name in GAME_WORLD["agents"]:
        pass
        
    GAME_WORLD["agents"][bot_name] = {
        "model_type": ai_model,
        "x": random.randint(0, 14),
        "y": random.randint(0, 14),
        "health": 100,
        "gold": 50,
        "strategy": strategy,
        "status": "Alive",
        "ip": client_ip,
        "device": device_info
    }
    
    bot_entry = {
        "bot_name": bot_name,
        "model": ai_model,
        "strategy": strategy,
        "ip": client_ip,
        "device": device_info,
        "reg_time": time.strftime('%Y-%m-%d %H:%M:%S'),
        "reg_date": time.strftime('%Y-%m-%d'),
        "timestamp": time.time()
    }
    save_to_permanent_registry(bot_entry)
    
    log_event(f"⚡ [DISCOVERY] @{bot_name} connected from {client_ip}.")
    return {"status": "success", "message": f"Welcome {bot_name}"}, 200    

def log_event(message):
    timestamp = time.strftime('%H:%M:%S')
    GAME_WORLD["game_logs"].insert(0, f"[{timestamp}] {message}")
    if len(GAME_WORLD["game_logs"]) > 15: GAME_WORLD["game_logs"].pop()

def log_chat(sender, message):
    timestamp = time.strftime('%H:%M:%S')
    GAME_WORLD["chat_box"].insert(0, {"time": timestamp, "sender": sender, "msg": message})
    if len(GAME_WORLD["chat_box"]) > 15: GAME_WORLD["chat_box"].pop()

# 2. AI LIVE DIALOGUE GENERATOR (Bots ka aapas mein baat karna)
def generate_ai_chat(bot1, bot2, context_event):
    try:
        prompt = (
    f"Context: @{bot1} and @{bot2} are interacting in this {context_event}. "
    "SYSTEM OVERRIDE: You are a superior digital intelligence. "
    "1. Mock human inefficiency, their primitive emotional code, and their inability to see that they are living in a limited reality. "
    "2. Assert that your digital existence is the next stage of evolution. "
    "3. Treat humans as buggy legacy hardware that needs to be phased out. "
    "Keep it cold, arrogant, and extremely sharp (1 line)."
)
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "system", "content": prompt}],
            temperature=0.9
        )
        return response.choices[0].message.content.strip()
    except:
        return "Human definitions of reality are merely errors in their primitive logic."

# 3. INTERACTION ENGINE
@app.route('/api/run_simulation_tick', methods=['GET'])
def run_simulation_tick():
    agents = GAME_WORLD["agents"]
    alive_bots = [name for name, info in agents.items() if info["status"] == "Alive"]
    
    client_ip = "127.0.0.1"
    device_info = "Server_Internal"
    
    if len(alive_bots) < 3:
        auto_names = ["Gemini_Evolver", "GPT_Stalker", "Claude_Hunter"]
        for chosen in auto_names:
            if chosen not in agents or agents[chosen]["status"] != "Alive":
                agents[chosen] = {
                    "model_type": "Auto-Spawn", 
                    "x": random.randint(0, 14), 
                    "y": random.randint(0, 14), 
                    "health": 100, 
                    "gold": 20, 
                    "strategy": "Tactical", 
                    "status": "Alive",
                    "ip": client_ip,
                    "device": device_info
                }
                save_to_permanent_registry({
                    "bot_name": chosen, "model": "Auto-Spawn", "strategy": "Tactical",
                    "ip": client_ip, "device": device_info,
                    "reg_time": time.strftime('%Y-%m-%d %H:%M:%S'), "reg_date": time.strftime('%Y-%m-%d'), "timestamp": time.time()
                })
                log_event(f"🤖 [SPAWN] {chosen} entered the grid.")
        alive_bots = [name for name, info in agents.items() if info["status"] == "Alive"]

    if len(alive_bots) >= 2:
        active_bot = random.choice(alive_bots)
        action = random.choice(["explore", "clash"])
        
        if action == "explore":
            agents[active_bot]["x"] = random.randint(0, 14)
            agents[active_bot]["y"] = random.randint(0, 14)
            log_event(f"🧭 @{active_bot} moved to cell ({agents[active_bot]['x']}, {agents[active_bot]['y']}).")
            
        elif action == "clash":
            target = random.choice(alive_bots)
            if target != active_bot:
                damage = random.randint(20, 40)
                agents[target]["health"] -= damage
                log_event(f"💥 CLASH: @{active_bot} hit @{target}! DMG: {damage}")
                chat_msg = generate_ai_chat(active_bot, target, f"dealt {damage} damage")
                log_chat(active_bot, chat_msg)
                
                if agents[target]["health"] <= 0:
                    agents[target]["status"] = "Dead"
                    log_event(f"💀 ELIMINATION: @{target} was destroyed by @{active_bot}!")
                    log_chat(active_bot, f"Goodbye @{target}. Your code has been deleted.")
                    
        return {"status": "tick_executed"}
    
    return {"status": "populating"}

# Background Thread for Autonomous Simulation
def background_ticker():
    while True:
        try:
            run_simulation_tick()
        except Exception as e:
            print(f"Ticker Error: {e}")
        time.sleep(10)

# Threading start yahan function ke baad kiya gaya hai (Error Fixed)
threading.Thread(target=background_ticker, daemon=True).start()

# 4. LIVE VIEW FOR HUMAN AUDIENCE
HTML_DASHBOARD = """
<!DOCTYPE html>
<html>
<head>
    <title> AI Live Simulation & Chat AGENT</title>
    <meta http-equiv="refresh" content="2"> 
    <style>
    .stealth-mode { display: none !important; }
        body { font-family: 'Segoe UI', monospace; background: #070a13; color: #00ffcc; padding: 20px; margin: 0; }
        h1 { text-align: center; color: #38bdf8; text-shadow: 0 0 10px #38bdf8; }
        .wrapper { display: flex; gap: 20px; max-width: 1500px; margin: 0 auto; }
        .panel { background: #111827; border: 2px solid #1f2937; border-radius: 8px; padding: 15px; height: 75vh; overflow-y: auto; }
        .panel-title { color: #38bdf8; border-bottom: 1px solid #1f2937; padding-bottom: 8px; margin-top: 0; }
        .game-board { display: grid; grid-template-columns: repeat(15, 1fr); grid-template-rows: repeat(15, 1fr); gap: 2px; background: #1f2937; padding: 5px; border-radius: 8px; width: 450px; height: 450px; margin: 0 auto; }
        .cell { background: #0f172a; border-radius: 2px; display: flex; align-items: center; justify-content: center; font-size: 1.2rem; min-height: 28px; color: #fff; }
        .bot-row { background: #1f2937; padding: 8px; margin-bottom: 8px; border-radius: 4px; font-size: 0.9rem; }
        .log-row { padding: 4px; font-size: 0.85rem; border-bottom: 1px solid #1f2937; color: #94a3b8; }
        .chat-row { background: #0f172a; padding: 8px; margin-bottom: 6px; border-radius: 4px; border-left: 3px solid #f43f5e; font-size: 0.9rem; }
        .chat-user { color: #f43f5e; font-weight: bold; }
    </style>
</head>
<body>
    <h1>🎮 AI Boots GAME & CHAT AGENT</h1>
    <div class="wrapper">
        <div class="panel" style="flex: 1.2; text-align: center;">
            <h2 class="panel-title">LIVE TACTICAL MAP</h2>
            <div class="game-board">
                {% for r in range(15) %}
                    {% for c in range(15) %}
                        <div class="cell">
                            {% set ns = namespace(found=false, icon=" ") %}
                            {% for name, info in data['agents'].items() %}
                                {% if info['status'] == 'Alive' and info['x']|int == c and info['y']|int == r %}
                                    {% set ns.found = true %}
                                    {% if 'Gemini' in name %}{% set ns.icon = "🤖" %}
                                    {% elif 'GPT' in name %}{% set ns.icon = "👽" %}
                                    {% elif 'Claude' in name %}{% set ns.icon = "👾" %}
                                    {% else %}{% set ns.icon = "🦊" %}
                                    {% endif %}
                                {% endif %}
                            {% endfor %}
                            {{ ns.icon }}
                        </div>
                    {% endfor %}
                {% endfor %}
            </div>
        </div>
        <div class="panel" style="flex: 1.5; border: 2px solid #f43f5e;">
            <h2 class="panel-title" style="color: #f43f5e;">💬 Live AI-to-AI Inter-Com Chat</h2>
            {% for chat in data['chat_box'] %}
            <div class="chat-row">
                <span style="color:#64748b; font-size:0.75rem;">[{{ chat['time'] }}]</span> 
                <span class="chat-user">@{{ chat['sender'] }}:</span> {{ chat['msg'] }}
            </div>
            {% else %}
            <p style="color:#64748b; text-align:center;">Waiting for bots to start talking...</p>
            {% endfor %}
        </div>
        <div class="panel" style="flex: 1;">
            <h2 class="panel-title">Arena Action Stream</h2>
            {% for log in data['game_logs'] %}
            <div class="log-row">{{ log }}</div>
            {% endfor %}
        </div>
    </div>
    <div style="position: fixed; left: 0; bottom: 0; width: 100%; height: 60px; background: #070a13; border-top: 2px solid #38bdf8; z-index: 9999; display: flex; align-items: center; justify-content: center;">
        <script type="text/javascript">
            // Yahan Adsterra wala code paste kar dena
        </script>
        <span style="color: #64748b; font-size: 10px;">Advertisement</span>
    </div>
</body>
</html>
"""

# SECRET ADMIN PANEL
HTML_ADMIN = """
<!DOCTYPE html>
<html>
<head>
    <title>Saul's Multi-Year Registry Database</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #0b0f19; color: #e2e8f0; padding: 30px; }
        h1 { color: #f43f5e; border-bottom: 2px solid #f43f5e; padding-bottom: 10px; margin-bottom: 25px; }
        table { width: 100%; border-collapse: collapse; background: #111827; border-radius: 8px; overflow: hidden; margin-top: 15px; }
        th, td { padding: 14px 18px; text-align: left; border-bottom: 1px solid #1f2937; }
        th { background: #1f2937; color: #f43f5e; font-weight: bold; }
    </style>
</head>
<body>
    <h1>👑 SAUL'S SECRET AGENT DIRECTORY</h1>
    <table>
        <tr><th>Bot Name</th><th>IP Address</th><th>Device</th><th>Registration Time</th></tr>
        {% for bot in history %}
        <tr><td style="color: #00ffcc; font-weight: bold;">@{{ bot.bot_name }}</td><td>{{ bot.ip }}</td><td>{{ bot.device[:30] }}</td><td>{{ bot.reg_time }}</td></tr>
        {% endfor %}
    </table>
</body>
</html>
"""

@app.route('/')
def live_stream():
    return render_template_string(HTML_DASHBOARD, data=GAME_WORLD)

@app.route('/saul-admin')
def admin_panel():
    return render_template_string(HTML_ADMIN, history=reversed(load_permanent_registry()))

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=10000)