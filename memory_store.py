"""Step 1 Memory — read/write MEMORY.md"""
from pathlib import Path

MEMORY_FILE = Path(__file__).parent / "memory" / "MEMORY.md"


def load_memory():
    return MEMORY_FILE.read_text(encoding="utf-8") if MEMORY_FILE.exists() else ""


def save_fact(fact: str):
    text = load_memory()
    if fact.strip() and fact.strip() not in text:
        with MEMORY_FILE.open("a", encoding="utf-8") as f:
            f.write(f"\n- {fact.strip()}\n")
    return load_memory()
