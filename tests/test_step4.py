"""Step 4 test."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from browser import open_page, open_page_text

def test():
    r = open_page("https://example.com")
    assert r["ok"], f"open fail: {r}"
    assert "Example Domain" in r["title"], f"title fail: {r['title']}"
    assert r["text"], "text empty"
    t = open_page_text("https://example.com")
    assert "Example Domain" in t
    bad = open_page("https://nonexistent.invalid12345.com")
    assert not bad["ok"], "bad url ko fail hona chahiye tha"
    print("Browser: PASS")
    print("Title:", r["title"])
    print("Headings:", r["headings"])
    print("Text start:", r["text"][:120])
    print("STEP 4 TEST PASSED")

if __name__ == "__main__":
    test()
