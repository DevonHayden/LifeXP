"""One command for setup, tests and running the app, on Windows and Mac.

python tools/dev.py setup      install everything the project needs
python tools/dev.py test       run every test
python tools/dev.py practice   run the tests for the practice exercise
python tools/dev.py start      open the app on this computer
"""

import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
WEB = ROOT / "web"
VENV = ROOT / ".venv"
VENV_PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

MIN_PYTHON = (3, 12)
MIN_NODE = 22


def run(command: list, folder: Path) -> None:
    result = subprocess.run([str(part) for part in command], cwd=folder)
    if result.returncode != 0:
        sys.exit(result.returncode)


def npm() -> str:
    found = shutil.which("npm")
    if not found:
        sys.exit("Node.js isn't installed, or this window was open before you installed it. "
                 "Install it from https://nodejs.org, then open a new window.")
    return found


def check_versions() -> None:
    if sys.version_info < MIN_PYTHON:
        sys.exit(f"LifeXP needs Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or later. "
                 f"This is {sys.version.split()[0]}.")
    npm()
    version = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()
    if int(version.lstrip("v").split(".")[0]) < MIN_NODE:
        sys.exit(f"LifeXP needs Node.js {MIN_NODE} or later. This is {version}.")


def setup() -> None:
    check_versions()
    if not VENV_PYTHON.exists():
        venv.create(VENV, with_pip=True)
    run([VENV_PYTHON, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-e", ".[dev]"], RULES)
    run([npm(), "ci"], WEB)
    print("\nSetup is finished. Next, run the tests.")


def require_setup() -> None:
    if not VENV_PYTHON.exists() or not (WEB / "node_modules").exists():
        sys.exit("Run the setup command first: tools/dev.py setup")


def test() -> None:
    run([VENV_PYTHON, "-m", "pytest"], RULES)
    run([npm(), "test"], WEB)
    print("\nAll tests passed.")


def practice() -> None:
    run([VENV_PYTHON, "-m", "pytest", "practice"], RULES)


def start() -> None:
    command = [npm(), "run", "dev"]
    if os.environ.get("CODESPACES") == "true":
        print("Codespaces will open LifeXP in a browser tab. If it doesn't, open the Ports tab\n"
              "and choose the globe next to LifeXP. Press Ctrl+C here to stop.")
    else:
        command += ["--", "--open"]
    run(command, WEB)


COMMANDS = {"setup": setup, "test": test, "practice": practice, "start": start}


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    if sys.argv[1] != "setup":
        require_setup()
    COMMANDS[sys.argv[1]]()


if __name__ == "__main__":
    main()
