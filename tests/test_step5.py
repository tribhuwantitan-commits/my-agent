"""Step 5 test."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from tools import write_file
from connectors.drive import DriveConnector
from connectors.instagram import InstagramConnector

def test():
    write_file("drive-test.txt", "Drive upload test")
    d = DriveConnector()
    r = d.upload("drive-test.txt")
    assert "upload ho gaya" in r, r
    assert "drive-test.txt" in d.list_files(), "drive list fail"
    assert "download ho gaya" in d.download("drive-test.txt")
    ig = InstagramConnector()
    r1 = ig.schedule_post("2026-12-12 10:00", "Test reel caption #test")
    assert "Schedule ho gaya" in r1, r1
    lst = ig.list_scheduled()
    assert "Test reel caption" in lst, lst
    assert "Cancel ho gaya" in ig.cancel_post(1)
    print("Drive + Instagram: PASS")
    print("Drive files:", d.list_files())
    print("Scheduled:", lst)
    print("STEP 5 TEST PASSED — connectors ka flow ready, real OAuth baad me lagega")

if __name__ == "__main__":
    test()
