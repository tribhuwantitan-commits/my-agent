"""Step 2 automated test."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from tools import list_files, read_file, write_file, fetch_url, web_search

def test():
    r = write_file("test-note.txt", "Hello Step 2, ye test file hai.")
    assert "Save ho gaya" in r, r
    assert "test-note.txt" in list_files(), "list me file nahi mili"
    assert "Hello Step 2" in read_file("test-note.txt"), "read fail"
    assert "File nahi mili" in read_file("nahi-hai.txt")
    # Bahar ki file block honi chahiye
    try:
        read_file("../agent.py")
        raise AssertionError("path escape block nahi hua")
    except ValueError:
        pass
    print("File tools: PASS")
    # Web tools — net ho to check karo, na ho to fail mat karo, bata do
    s = web_search("Muse Meta personal AI agent")
    print("Search result:", s[:200])
    f = fetch_url("https://example.com")
    print("Fetch result:", f[:200])
    print("STEP 2 TEST PASSED (file tools pakka, web tools net pe depend karte hain)")

if __name__ == "__main__":
    test()
