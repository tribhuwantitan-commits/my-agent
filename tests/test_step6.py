"""Step 6 test."""
import sys
from pathlib import Path
from datetime import datetime, timedelta
sys.path.insert(0, str(Path(__file__).parent.parent))
from scheduler import add_job, list_jobs, run_due

def test():
    past = (datetime.now() - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M")
    future = (datetime.now() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")
    r = add_job(past, "/list", "test due job")
    assert "Job add ho gaya" in r, r
    add_job(future, "/list", "test future job")
    out = run_due()
    assert "done" in out and "Files:" in out, f"due run fail: {out}"
    lst = list_jobs()
    assert "done" in lst and "pending" in lst, lst
    print("Scheduler: PASS")
    print("Run due:", out)
    print("Jobs:", lst)
    print("STEP 6 TEST PASSED")

if __name__ == "__main__":
    test()
