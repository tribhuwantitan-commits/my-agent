"""FadeHost / generic bot hosts entry point.

Kuch hosts default me bot.py dhoondte hain. Ye file sirf
run_24x7.py ko chalati hai — Telegram polling + scheduler.
Start command: python3 bot.py
Token: TELEGRAM_BOT_TOKEN env var me rakho.
"""
from run_24x7 import main

if __name__ == "__main__":
    main()
