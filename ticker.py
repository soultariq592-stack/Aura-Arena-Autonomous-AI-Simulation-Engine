import time
import requests

# Port ko 5000 se badal kar 10000 kar diya taake game_arena se connect ho sake
URL = "http://127.0.0.1:10000/api/run_simulation_tick"

print("⏳ Ticker loop starting... Sending ticks to port 10000 every 2 seconds.")

while True:
    try:
        response = requests.get(URL)
        print("🤖 Tick Executed:", response.json())
    except Exception as e:
        print("❌ Error connecting to server:", e)
    
    time.sleep(2)