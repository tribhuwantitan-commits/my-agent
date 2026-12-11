"""Step 3 live runner — Telegram se messages padho, jawab bhejo.

Do tareeke, jo milega wahi use hoga:
1. Render / PC / VPS pe: TELEGRAM_BOT_TOKEN env var ho to seedha
   api.telegram.org ko call karo (stdlib urllib, koi extra package nahi).
   Yehi tareeka Render pe chalega — waha Muse ka vault helper nahi hota.
2. Is VM (Muse) pe: env token na ho to stored credential wala helper
   ~/workspace/custom-connectors/custom.telegram-bot/bin/telegram-cli.py
   use karo, jaise pehle karta tha.

Run one poll (test): python3 telegram_bot_connector.py --once
Run live: python3 telegram_bot_connector.py
"""
import json, os, subprocess, sys, time, urllib.request, urllib.parse
from pathlib import Path
from telegram_bot import process_text

HELPER = Path.home() / "workspace/custom-connectors/custom.telegram-bot/bin/telegram-cli.py"
OFFSET_FILE = Path(__file__).parent / "last_update_id.txt"


def _direct_call(method, data=None):
    """Render/PC mode: TELEGRAM_BOT_TOKEN env se seedha Telegram API."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN nahi mila")
    # getUpdates/getMe: GET se kaam chal jata hai, POST ki zarurat nahi.
    # Isse kuch proxy/network pe POST block hone par bhi poll chalta hai.
    if method in ("getUpdates", "getMe"):
        qs = urllib.parse.urlencode(data or {})
        url = f"https://api.telegram.org/bot{token}/{method}" + (f"?{qs}" if qs else "")
        req = urllib.request.Request(url, method="GET")
    else:
        url = f"https://api.telegram.org/bot{token}/{method}"
        body = urllib.parse.urlencode(data or {}).encode() if data else None
        req = urllib.request.Request(url, data=body, method="POST" if body else "GET")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _helper_call(*args):
    out = subprocess.run([sys.executable, str(HELPER), *args], capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stdout + out.stderr)
    return json.loads(out.stdout)


def cli(*args):
    """Ek hi call — env token ho to direct, nahi to vault helper."""
    if os.environ.get("TELEGRAM_BOT_TOKEN", "").strip():
        method = args[0]
        data = {}
        i = 1
        while i < len(args):
            if args[i] == "--offset" and i + 1 < len(args):
                data["offset"] = args[i + 1]; i += 2
            elif args[i] == "--timeout" and i + 1 < len(args):
                data["timeout"] = args[i + 1]; i += 2
            elif args[i] == "--chat-id" and i + 1 < len(args):
                data["chat_id"] = args[i + 1]; i += 2
            elif args[i] == "--text" and i + 1 < len(args):
                data["text"] = args[i + 1]; i += 2
            else:
                i += 1
        return _direct_call(method, data)
    return _helper_call(*args)


def load_offset():
    try:
        return int(OFFSET_FILE.read_text().strip())
    except Exception:
        return None


def save_offset(offset):
    OFFSET_FILE.write_text(str(offset))


def poll_once():
    # Timeout wala long-poll POST nahi bhejte — sirf GET poll.
    # Runner har 30 sec me waise bhi check karta hai, to long-poll ki zarurat nahi.
    args = ["getUpdates"]
    offset = load_offset()
    if offset:
        args += ["--offset", str(offset)]
    updates = cli(*args)
    results = updates.get("result", [])
    replies = []
    max_id = offset
    for upd in results:
        uid = upd.get("update_id")
        if uid is not None:
            max_id = uid + 1 if max_id is None else max(max_id, uid + 1)
        msg = upd.get("message", {})
        chat_id = msg.get("chat", {}).get("id")
        text = msg.get("text", "")
        if chat_id and text:
            reply = process_text(text)
            sent = cli("sendMessage", "--chat-id", str(chat_id), "--text", reply)
            replies.append((chat_id, text, reply, sent.get("ok")))
    if max_id:
        save_offset(max_id)
    return results, replies


def main():
    once = "--once" in sys.argv
    mode = "direct TELEGRAM_BOT_TOKEN" if os.environ.get("TELEGRAM_BOT_TOKEN", "").strip() else "vault helper"
    print(f"Telegram bot ({mode} mode) ready.")
    if once:
        results, replies = poll_once()
        print(f"Updates: {len(results)}, replies sent: {len(replies)}")
        for chat_id, text, reply, ok in replies:
            print(f"chat {chat_id}: {text!r} -> {reply[:120]!r} ok={ok}")
        return
    while True:
        try:
            results, replies = poll_once()
            for chat_id, text, reply, ok in replies:
                print(f"Replied to {chat_id}: {reply[:120]}")
            time.sleep(2)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print("Poll error:", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
