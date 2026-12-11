"""Step 5 Drive Connector — local backend now, Google API later.

Real Google Drive ke liye OAuth token chahiye hota hai, jo
Google Cloud me app bana ke milta hai. Uske bina abhi
local folder ko Drive mana gaya hai, taaki upload/list/
download ka flow test ho sake. API lagate hi yahi functions
real Drive ko call karenge, agent ka code nahi badlega.
"""
import shutil
from pathlib import Path

DRIVE_ROOT = Path(__file__).parent.parent / "workspace" / "drive"
DRIVE_ROOT.mkdir(parents=True, exist_ok=True)

class DriveConnector:
    def __init__(self, backend="local"):
        self.backend = backend

    def list_files(self):
        return sorted([p.name for p in DRIVE_ROOT.iterdir() if p.is_file()])

    def upload(self, local_name: str):
        src = Path(__file__).parent.parent / "workspace" / local_name
        if not src.exists():
            return f"File nahi mili: {local_name}"
        dst = DRIVE_ROOT / src.name
        shutil.copy2(src, dst)
        return f"Drive me upload ho gaya: {src.name}"

    def download(self, drive_name: str):
        src = DRIVE_ROOT / drive_name
        if not src.exists():
            return f"Drive me file nahi mili: {drive_name}"
        dst = Path(__file__).parent.parent / "workspace" / drive_name
        shutil.copy2(src, dst)
        return f"Drive se download ho gaya: {drive_name}"

    def connect_google(self):
        return ("Google Drive real connect ke liye OAuth chahiye. "
                "Google Cloud me app banao, OAuth client ID lo, phir token lagao. "
                "Abhi local backend chal raha hai.")
