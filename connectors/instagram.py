"""Step 5 Instagram Connector — schedule store now, real API later.

Real Instagram posting ke liye Meta Accounts Center / Graph API
access chahiye hota hai. Uske bina abhi scheduled posts ko
ek JSON file me save kiya jata hai, taaki schedule/list/cancel
ka flow test ho sake.
"""
import json
from pathlib import Path
from datetime import datetime

STORE = Path(__file__).parent.parent / "workspace" / "scheduled_posts.json"

def _load():
    if STORE.exists():
        return json.loads(STORE.read_text(encoding="utf-8"))
    return []

def _save(posts):
    STORE.write_text(json.dumps(posts, indent=2), encoding="utf-8")

class InstagramConnector:
    def __init__(self, account="zoo_maniaog"):
        self.account = account

    def schedule_post(self, when: str, caption: str, media: str = ""):
        posts = _load()
        post = {"id": len(posts) + 1, "account": self.account, "when": when, "caption": caption, "media": media, "status": "scheduled"}
        posts.append(post)
        _save(posts)
        return f"Schedule ho gaya: #{post['id']} {when} pe @{self.account} — {caption[:80]}"

    def list_scheduled(self):
        posts = _load()
        if not posts:
            return "Koi scheduled post nahi hai."
        return "\n".join(f"#{p['id']} {p['when']} @{p['account']}: {p['caption'][:80]} [{p['status']}]" for p in posts)

    def cancel_post(self, post_id: int):
        posts = _load()
        for p in posts:
            if p["id"] == post_id:
                p["status"] = "cancelled"
                _save(posts)
                return f"Cancel ho gaya: #{post_id}"
        return f"Post nahi mili: #{post_id}"

    def connect_real(self):
        return ("Real Instagram ke liye Meta Accounts Center se connect karna padega. "
                "Abhi schedule store chal raha hai.")
