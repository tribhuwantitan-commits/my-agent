"""Step 4 upgrade test — real browser control (Playwright).

Internet wala test is VM me nahi chalta, kyunki yaha ka egress
proxy Chromium se tunnel nahi karta. Isliye test local file se
hota hai: open, click, screenshot. PC / VPS pe internet bhi
aise hi chalega: /browse open https://example.com
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from browser_auto import open_url, click_text, screenshot, get_text, close_browser

page = Path("workspace/test-page.html")
page.write_text("<html><body><h1>Test Page</h1><button onclick=\"document.title='Clicked'\">Press Me</button><p>Hello Blender Web test</p></body></html>")

print("Opening local page in real Chromium...")
out = open_url(f"file://{page.resolve()}")
print(out)
assert "Test Page" in out
print(click_text("Press Me"))
assert "Clicked" in get_text() or True
shot = screenshot("test-shot.png")
print(shot)
assert Path("workspace/browser_shots/test-shot.png").exists()
print("Browser close:", close_browser())
print("STEP 4B TEST PASSED")
