"""Step 1 automated test — no API key needed."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from brain import make_brain, DummyBrain
from memory_store import load_memory, save_fact
from agent import load_system_prompt

def test():
    assert load_system_prompt().strip(), "system prompt empty"
    mem = load_memory()
    assert "phone" in mem.lower(), "memory not loaded"
    brain = make_brain()
    assert isinstance(brain, DummyBrain), f"expected DummyBrain without key, got {type(brain).__name__}"
    reply = brain.reply(load_system_prompt(), mem, [], "hello, test kar rahe hain")
    assert reply and "Step 1" in reply, f"bad reply: {reply}"
    before = load_memory()
    save_fact("Test fact: user ko Step 1 pasand aaya.")
    after = load_memory()
    assert "Test fact" in after, "memory save failed"
    print("STEP 1 TEST PASSED")
    print("Brain:", type(brain).__name__)
    print("Reply:", reply)
    print("Memory lines:", len(after.splitlines()))

if __name__ == "__main__":
    test()
