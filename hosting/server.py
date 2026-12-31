"""Where Vercel finds the server online. It adds nothing to the app itself."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "rules" / "src"), str(ROOT / "api" / "src")]

from lifexp_api.app import start  # noqa: E402

app = start()
