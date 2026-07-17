from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
SERVICES = ROOT / "services"

for app_dir in SERVICES.glob("*/app"):
    sys.path.insert(0, str(app_dir))
