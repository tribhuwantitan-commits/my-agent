"""Step 3 live runner — uses the stored Telegram Bot credential.

No token in env or files. It calls the custom connector helper
~/workspace/custom-connectors/custom.telegram-bot/bin/telegram-cli.py
which swaps in the real token via the Secure Vault surrogate.

Run one poll (test): python3 telegram_bot_connector.py --once
Run live: python3 telegram_bot_connector.py
"""
import json, subprocess, sys, time
from pathlib import Path
from telegram_bot import process_text

HELPER = Path.home() / "workspace/custom-connectors/custom.telegram-bot/bin/telegram-cli.py"
OFFSET_FILE = Path(__file__).parent / "last_update_id.txt"

def cli(*args):
    out = subprocess.run([sys.executable, str(HELPER), *args], capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stdout + out.stderr)
    return json.loads(out.stdout)

def load_offset():
    try:
        return int(OFFSET_FILE.read_text().strip())
    except Exception:
        return None

def save_offset(offset):
    OFFSET_FILE.write_text(str(offset))

def poll_once():
    args = ["getUpdates", "--timeout", "5"]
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
    print("Telegram bot (connector mode) ready.")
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
