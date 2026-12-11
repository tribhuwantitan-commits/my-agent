"""Step 4 Browser Tool — text browser, stdlib only.

Full JS browser (Playwright) baad me lagega, is Step me
agent kisi bhi page ko khol ke uska title, headings aur
links nikal sakta hai. Yehi Muse ke browser ka pehla step hai.
"""
import re, html, urllib.request, urllib.parse
from tools import web_search

def open_page(url: str):
    if not url.startswith("http"):
        url = "https://" + url
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MyAgent/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            raw = r.read().decode("utf-8", errors="ignore")
            final_url = r.geturl()
    except Exception as e:
        return {"ok": False, "error": str(e), "url": url}
    title = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
    title = html.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip() if title else "No title"
    heads = re.findall(r"<h[12][^>]*>(.*?)</h[12]>", raw, re.S | re.I)
    heads = [html.unescape(re.sub(r"<[^>]+>", "", h)).strip() for h in heads[:5]]
    heads = [h for h in heads if h]
    links = re.findall(r'href="(https?://[^"]+)"', raw)
    links = list(dict.fromkeys(links))[:5]
    text = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(re.sub(r"\s+", " ", text)).strip()
    return {"ok": True, "url": final_url, "title": title, "headings": heads, "links": links, "text": text[:1500]}

def open_page_text(url: str) -> str:
    r = open_page(url)
    if not r["ok"]:
        return f"Page nahi khula: {r['error']}"
    out = f"Title: {r['title']}\nURL: {r['url']}\n"
    if r["headings"]:
        out += "Headings: " + " | ".join(r["headings"]) + "\n"
    out += "Text: " + r["text"][:800]
    return out

def search_and_open(query: str) -> str:
    s = web_search(query)
    return f"Search:\n{s}\n\nNote: pehla result kholne ke liye /open <url> use karo."
