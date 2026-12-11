"""Step 3 Telegram Bot — phone se agent se baat karo.

No extra pip package needed, sirf Python stdlib.
Token: TELEGRAM_BOT_TOKEN env var me rakho.

Run: TELEGRAM_BOT_TOKEN=<token> python3 telegram_bot.py
Token ke bina ye file sirf test mode me chalegi.
"""
import os
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path

from brain import make_brain
from memory_store import load_memory, save_fact
from agent import load_system_prompt, handle_tool_command

BASE = Path(__file__).parent


def process_text(user_text: str, brain=None, memory=None):
    """Telegram se aaya message -> reply. Network ke bina test ho sakta hai."""
    if brain is None:
        brain = make_brain()
    if memory is None:
        memory = load_memory()
    system_prompt = load_system_prompt()
    t = user_text.strip()
    if not t:
        return "Kuch likho bro."
    if t.lower() == "/start":
        return "Hello bro, main MyAgent hoon. Tumhara personal agent ban raha hoon. Mujhse baat karo, file banao, search karo — /list se files dekho."
    if t.lower().startswith("mera naam"):
        name = t[9:].strip().rstrip(" hai").strip()
        if name:
            save_fact(f"User ka naam {name} hai.")
            return f"Ok {name}, naam yaad rakh liya."
    tool_reply = handle_tool_command(t)
    if tool_reply is not None:
        return tool_reply
    return brain.reply(system_prompt, memory, [], t)


class TelegramBot:
    def __init__(self, token):
        self.token = token
        self.base = f"https://api.telegram.org/bot{token}"
        self.brain = make_brain()

    def _api(self, method, data=None):
        url = self.base + "/" + method
        body = urllib.parse.urlencode(data or {}).encode() if data else None
        req = urllib.request.Request(url, data=body, method="POST" if body else "GET")
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    def send(self, chat_id, text):
        return self._api("sendMessage", {"chat_id": chat_id, "text": text[:4000]})

    def run(self):
        print("Telegram bot chal raha hai. Stop karne ke liye Ctrl+C dabao.")
        offset = None
        while True:
            try:
                data = {"timeout": 30}
                if offset:
                    data["offset"] = offset
                result = self._api("getUpdates", data)
                for upd in result.get("result", []):
                    offset = upd["update_id"] + 1
                    msg = upd.get("message", {})
                    chat_id = msg.get("chat", {}).get("id")
                    text = msg.get("text", "")
                    if chat_id and text:
                        reply = process_text(text, brain=self.brain)
                        self.send(chat_id, reply)
            except KeyboardInterrupt:
                break
            except Exception as e:
                print("Poll error, 5 sec me retry:", e)
                time.sleep(5)


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print("TELEGRAM_BOT_TOKEN nahi mila.")
        print("BotFather se token banao, phir aise chalao:")
        print("TELEGRAM_BOT_TOKEN=<token> python3 telegram_bot.py")
        print("Test ke liye: python3 tests/test_step3.py")
        return
    TelegramBot(token).run()


if __name__ == "__main__":
    main()
