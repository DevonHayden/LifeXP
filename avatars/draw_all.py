"""Draws the figures and saves them for the app. Add names to draw only some: draw_all.py wolf"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
PICTURES = HERE.parent / "web" / "src" / "avatars"
TOPS = ("hoodie", "tee", "longsleeve", "tank")
FIGURES = {f"{person}-{top}": (person, top) for person in ("man", "woman") for top in TOPS} | {"wolf": ("wolf", "x")}

# Every person is cropped the same way, so changing a shirt doesn't move them.
PERSON_CROP = (240, 68, 660, 1152)
WOLF_CROP = (215, 212, 735, 986)

for name in sys.argv[1:] or FIGURES:
    kind, top = FIGURES[name]
    with tempfile.TemporaryDirectory() as folder:
        drawing = Path(folder) / "figure.png"
        subprocess.run([sys.executable, HERE / "cel.py", kind, top, drawing, "1", "full"], check=True, stdout=subprocess.DEVNULL)
        picture = Image.open(drawing).crop(WOLF_CROP if kind == "wolf" else PERSON_CROP)
    picture.save(PICTURES / f"{name}.webp", quality=90, method=6)
    print(f"Saved {name}.webp")
