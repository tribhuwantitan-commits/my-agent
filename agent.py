"""Step 1+2 Agent — chat loop with tools.

Run: python3 agent.py
Commands (chat me bhi chalenge):
  /list                 — workspace ki files dikhao
  /read <file>          — file padho
  /write <file> <text>  — file likho
  /search <query>       — web search karo
  /fetch <url>          — page ka text lao
  exit                  — band karo
"""
from pathlib import Path
from brain import make_brain
from memory_store import load_memory, save_fact
from tools import list_files, read_file, write_file, web_search, fetch_url
from browser import open_page_text
import browser_auto
from connectors.drive import DriveConnector
from connectors.instagram import InstagramConnector

BASE = Path(__file__).parent


def load_system_prompt():
    return (BASE / "prompts" / "system.md").read_text(encoding="utf-8")


def handle_tool_command(user_text: str):
    t = user_text.strip()
    low = t.lower()
    if low in ("/list", "file list karo", "files dikhao"):
        files = list_files()
        return "Files: " + (", ".join(files) if files else "koi file nahi hai")
    if low.startswith("/read ") or low.startswith("ye file padho "):
        name = t.split(" ", 1)[1].strip() if t.startswith("/") else t.split("padho ", 1)[1].strip()
        return read_file(name)
    if low.startswith("/write "):
        rest = t[7:].strip()
        name, _, content = rest.partition(" ")
        return write_file(name, content) if content else "Pehle text bhi do: /write file.txt tumhara text"
    if low.startswith("/search ") or low.startswith("search karo "):
        q = t.split(" ", 1)[1].strip() if t.startswith("/") else t.split("karo ", 1)[1].strip()
        return web_search(q)
    if low.startswith("/fetch "):
        return fetch_url(t[7:].strip())
    if low.startswith("/open "):
        return open_page_text(t[6:].strip())
    if low.startswith("/browse open "):
        return browser_auto.open_url(t[13:].strip())
    if low == "/browse text":
        return browser_auto.get_text()
    if low.startswith("/browse click "):
        return browser_auto.click_text(t[14:].strip())
    if low.startswith("/browse type "):
        return browser_auto.type_text(t[13:].strip())
    if low.startswith("/browse press "):
        return browser_auto.press_key(t[14:].strip())
    if low.startswith("/browse eval "):
        return browser_auto.eval_js(t[13:].strip())
    if low.startswith("/browse shot"):
        name = t[12:].strip() or "shot.png"
        return browser_auto.screenshot(name)
    if low == "/browse close":
        return browser_auto.close_browser()
    if low == "/drive list":
        files = DriveConnector().list_files()
        return "Drive files: " + (", ".join(files) if files else "koi file nahi hai")
    if low.startswith("/drive upload "):
        return DriveConnector().upload(t[14:].strip())
    if low == "/insta list":
        return InstagramConnector().list_scheduled()
    if low.startswith("/insta schedule "):
        rest = t[16:].strip()
        parts = rest.split(" ", 2)
        if len(parts) < 3:
            return "Aise bhejo: /insta schedule 2026-12-12 10:00 tumhara caption"
        when = parts[0] + " " + parts[1]
        return InstagramConnector().schedule_post(when, parts[2])
    return None


def main():
    system_prompt = load_system_prompt()
    memory = load_memory()
    brain = make_brain()
    print(f"MyAgent ready. Brain: {type(brain).__name__} | Tools: list/read/write/search/fetch")
    print("Memory loaded:", len(memory), "chars. Type 'exit' to quit.")
    history = []
    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not user_text:
            continue
        if user_text.lower() == "exit":
            break
        if user_text.lower().startswith("mera naam"):
            name = user_text[9:].strip().rstrip(" hai").strip()
            if name:
                memory = save_fact(f"User ka naam {name} hai.")
                print(f"Agent: Ok {name}, naam yaad rakh liya.")
                continue
        tool_reply = handle_tool_command(user_text)
        if tool_reply is not None:
            print("Agent:", tool_reply)
            history.append({"role": "user", "content": user_text})
            history.append({"role": "assistant", "content": tool_reply})
            continue
        reply = brain.reply(system_prompt, memory, history, user_text)
        print("Agent:", reply)
        history.append({"role": "user", "content": user_text})
        history.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
