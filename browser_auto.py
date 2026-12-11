"""Step 4 upgrade — Real browser control, Muse jaisa.

Ye text browser nahi hai, ye asli Chromium chalata hai (Playwright).
Isse agent web apps ko control kar sakta hai — jaise Blender Web
(developer.puter.com/labs/blender-web/), click karna, type karna,
code paste karna, screenshot lena.

Install (PC / VPS pe, ek baar):
  pip install playwright
  python3 -m playwright install chromium

Render free (512 MB RAM) pe Chromium mushkil se chalega / crash
ho sakta hai — browser ke liye 1-2 GB RAM chahiye. Isliye ye
Step PC ya 1 GB+ VPS pe test karna, Render free pe nahi.

Commands (agent.py / Telegram se):
  /browse open <url>     — page kholo, jaise Blender Web
  /browse text            — page ka dikhai dene wala text lao
  /browse click <text>    — us text wale button/link pe click karo
  /browse type <text>     — focused box me type karo
  /browse press <key>     — Enter / Tab / Escape jaise key dabao
  /browse eval <js>       — page me JavaScript chalao
  /browse shot            — screenshot lo, workspace/browser_shots/ me
  /browse close           — browser band karo

Safety: login / payment wale kaam me user ki approval chahiye,
password kabhi code/file me mat likho.
"""
import os
from pathlib import Path

BASE = Path(__file__).parent
SHOTS = BASE / "workspace" / "browser_shots"
SHOTS.mkdir(parents=True, exist_ok=True)

_pw = None
_browser = None
_page = None

def _ensure():
    global _pw, _browser, _page
    if _page is not None:
        return _page
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise RuntimeError("Playwright install nahi hai. PC pe chalao: pip install playwright && python3 -m playwright install chromium")
    _pw = sync_playwright().start()
    # Proxy sirf tabhi use karo jab user khud MYAGENT_PROXY de.
    # Is VM ka egress proxy Chromium se tunnel nahi karta, aur
    # PC/Render/VPS pe aam taur pe koi proxy nahi hota.
    proxy = os.environ.get("MYAGENT_PROXY")
    kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage", "--no-proxy-server"]}
    if proxy:
        kwargs["proxy"] = {"server": proxy}
    _browser = _pw.chromium.launch(**kwargs)
    _page = _browser.new_page(viewport={"width": 1280, "height": 800})
    return _page

def open_url(url: str) -> str:
    if not (url.startswith("http") or url.startswith("file://") or url.startswith("data:")):
        url = "https://" + url
    try:
        page = _ensure()
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2000)
        return f"Browser khul gaya: {page.url}\nTitle: {page.title()}\nText: {page.inner_text('body')[:600]}"
    except Exception as e:
        return f"Browser nahi khula: {e}"

def get_text() -> str:
    try:
        page = _ensure()
        return f"URL: {page.url}\nTitle: {page.title()}\nText: {page.inner_text('body')[:1200]}"
    except Exception as e:
        return f"Text nahi mila: {e}"

def click_text(text: str) -> str:
    try:
        page = _ensure()
        page.get_by_text(text, exact=False).first.click(timeout=10000)
        page.wait_for_timeout(1000)
        return f"Click ho gaya: {text}\nAb page: {page.title()}"
    except Exception as e:
        return f"Click nahi hua '{text}': {e}"

def type_text(text: str) -> str:
    try:
        page = _ensure()
        page.keyboard.type(text)
        return f"Type ho gaya: {text[:100]}"
    except Exception as e:
        return f"Type nahi hua: {e}"

def press_key(key: str) -> str:
    try:
        page = _ensure()
        page.keyboard.press(key)
        page.wait_for_timeout(500)
        return f"Key dabai: {key}"
    except Exception as e:
        return f"Key nahi dabi: {e}"

def eval_js(js: str) -> str:
    try:
        page = _ensure()
        out = page.evaluate(js)
        return f"JS result: {str(out)[:800]}"
    except Exception as e:
        return f"JS nahi chala: {e}"

def screenshot(name: str = "shot.png") -> str:
    try:
        page = _ensure()
        if not name.endswith(".png"):
            name += ".png"
        path = SHOTS / name
        page.screenshot(path=str(path))
        return f"Screenshot saved: workspace/browser_shots/{name}"
    except Exception as e:
        return f"Screenshot nahi liya: {e}"

def close_browser() -> str:
    global _pw, _browser, _page
    try:
        if _browser:
            _browser.close()
        if _pw:
            _pw.stop()
    except Exception:
        pass
    _pw = _browser = _page = None
    return "Browser band ho gaya."
