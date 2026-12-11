"""Step 3 test — bina Telegram token ke, bina net ke."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from telegram_bot import process_text
from tools import write_file

def test():
    write_file("hello.txt", "Hello bro ye Step 2 test hai")
    r1 = process_text("hello, kaise ho?")
    assert r1 and "Step 1" in r1 or "DummyBrain" in r1, f"chat fail: {r1}"
    r2 = process_text("/list")
    assert "hello.txt" in r2, f"list fail: {r2}"
    r3 = process_text("/read hello.txt")
    assert "Hello bro" in r3, f"read fail: {r3}"
    r4 = process_text("/search Muse Meta personal AI agent")
    assert "Muse" in r4, f"search fail: {r4}"
    print("Telegram process_text: PASS")
    print("chat:", r1[:120])
    print("list:", r2)
    print("read:", r3)
    print("search:", r4[:200])
    print("STEP 3 TEST PASSED — bot logic ready, sirf token lagana baki hai")

if __name__ == "__main__":
    test()
