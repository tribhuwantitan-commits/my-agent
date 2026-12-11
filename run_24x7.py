"""Step 6 24x7 runner — bot + scheduler ek saath.

Har 30 sec me: Telegram messages check karo, due jobs chalao.
Test ek baar: python3 run_24x7.py --once
Live: python3 run_24x7.py  (Ctrl+C se band karo)

Render free pe chalane ke liye: ye runner PORT env milne pe
ek chota web server bhi chalata hai (/health). UptimeRobot
usko har 5 minute me ping karega, to Render ko inbound
traffic milta rahega aur service 15 minute me sleep nahi hogi.
Yehi trick user ki Render websites pe kaam karti hai.
"""
import os, sys, time, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram_bot_connector import poll_once
from scheduler import run_due

def start_health_server():
    port = int(os.environ.get("PORT", "0") or 0)
    if not port:
        return None
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok")
        def log_message(self, *a):
            pass
    srv = HTTPServer(("0.0.0.0", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print(f"Health server on port {port} — /health ok")
    return srv

def main():
    once = "--once" in sys.argv
    start_health_server()
    print("24x7 runner ready. Telegram + Scheduler chal raha hai.")
    while True:
        try:
            results, replies = poll_once()
            due = run_due()
            print(f"Telegram updates: {len(results)}, replies: {len(replies)} | Scheduler: {due[:120]}")
        except Exception as e:
            print("Runner error:", e)
        if once:
            break
        time.sleep(30)

if __name__ == "__main__":
    main()
