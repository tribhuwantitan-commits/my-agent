"""Step 2 Tools — safe, workspace-only.

Agent sirf apne workspace folder ke andar files ko
padh / likh sakta hai. Bahar ki files ko haath nahi lagata.
Yehi safety rule Muse me bhi hota hai.
"""
import re
import html
import json
import urllib.request
import urllib.parse
from pathlib import Path

WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(exist_ok=True)


def _safe_path(name: str) -> Path:
    p = (WORKSPACE / name).resolve()
    if not p.is_relative_to(WORKSPACE.resolve()):
        raise ValueError("Bahar ki file allowed nahi hai")
    return p


def list_files():
    return sorted([p.name for p in WORKSPACE.iterdir() if p.is_file()])


def read_file(name: str) -> str:
    p = _safe_path(name)
    if not p.exists():
        return f"File nahi mili: {name}"
    return p.read_text(encoding="utf-8")


def write_file(name: str, content: str) -> str:
    p = _safe_path(name)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"Save ho gaya: {name} ({len(content)} chars)"


def fetch_url(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MyAgent/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            text = r.read().decode("utf-8", errors="ignore")
        text = re.sub(r"<script.*?</script>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(re.sub(r"\s+", " ", text)).strip()
        return text[:2000] or "Page khali mili"
    except Exception as e:
        return f"Fetch fail hua: {e}"


def web_search(query: str) -> str:
    """DuckDuckGo HTML search, no API key needed."""
    try:
        url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers={"User-Agent": "MyAgent/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            text = r.read().decode("utf-8", errors="ignore")
        titles = re.findall(r'class="result__a"[^>]*>(.*?)</a>', text)
        titles = [html.unescape(re.sub(r"<[^>]+>", "", t)).strip() for t in titles[:5]]
        titles = [t for t in titles if t]
        if titles:
            return "\n".join(f"{i+1}. {t}" for i, t in enumerate(titles))
        # Fallback: Wikipedia search
        wiki = "https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=" + urllib.parse.quote(query) + "&format=json"
        req2 = urllib.request.Request(wiki, headers={"User-Agent": "MyAgent/1.0"})
        with urllib.request.urlopen(req2, timeout=10) as r2:
            data = json.load(r2)
        hits = [h["title"] for h in data.get("query", {}).get("search", [])[:5]]
        if hits:
            return "\n".join(f"{i+1}. {t} (Wikipedia)" for i, t in enumerate(hits))
        return "Search me kuch nahi mila, net check karo."
    except Exception as e:
        return f"Search fail hua: {e}"
