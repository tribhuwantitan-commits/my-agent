"""Step 6 Scheduler — time pe kaam karna.

Jobs ko workspace/jobs.json me save karta hai.
Har job: kab karna hai, kya karna hai, ho gaya ya nahi.

Run due jobs: python3 scheduler.py --check
Add job: python3 scheduler.py --add "2026-12-11 15:00" "/list"
List: python3 scheduler.py --list
"""
import json, sys
from pathlib import Path
from datetime import datetime

JOBS_FILE = Path(__file__).parent / "workspace" / "jobs.json"

def _load():
    if JOBS_FILE.exists():
        return json.loads(JOBS_FILE.read_text(encoding="utf-8"))
    return []

def _save(jobs):
    JOBS_FILE.write_text(json.dumps(jobs, indent=2), encoding="utf-8")

def add_job(when: str, action: str, note: str = ""):
    jobs = _load()
    job = {"id": len(jobs) + 1, "when": when, "action": action, "note": note, "status": "pending", "result": ""}
    jobs.append(job)
    _save(jobs)
    return f"Job add ho gaya: #{job['id']} {when} — {action}"

def list_jobs():
    jobs = _load()
    if not jobs:
        return "Koi job nahi hai."
    return "\n".join(f"#{j['id']} {j['when']} {j['action']} [{j['status']}]" for j in jobs)

def run_due(now: str = None):
    from telegram_bot import process_text
    now_dt = datetime.fromisoformat(now) if now else datetime.now()
    jobs = _load()
    ran = []
    for j in jobs:
        if j["status"] != "pending":
            continue
        try:
            when_dt = datetime.fromisoformat(j["when"])
        except Exception:
            continue
        if when_dt <= now_dt:
            result = process_text(j["action"])
            j["status"] = "done"
            j["result"] = result[:500]
            ran.append(j)
    _save(jobs)
    if not ran:
        return "Koi due job nahi hai."
    return "\n".join(f"#{j['id']} done: {j['result'][:200]}" for j in ran)

def main():
    if "--list" in sys.argv:
        print(list_jobs()); return
    if "--add" in sys.argv:
        i = sys.argv.index("--add")
        when = sys.argv[i+1] if len(sys.argv) > i+1 else ""
        action = sys.argv[i+2] if len(sys.argv) > i+2 else "/list"
        print(add_job(when, action)); return
    if "--check" in sys.argv:
        print(run_due()); return
    print(__doc__)

if __name__ == "__main__":
    main()
