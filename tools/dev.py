"""One command for setup, tests and running the app, on Windows and Mac.

python tools/dev.py setup      install everything the project needs
python tools/dev.py test       run every test
python tools/dev.py start      open the app on this computer
"""

import hashlib
import os
import shutil
import socket
import subprocess
import sys
import time
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
API = ROOT / "api"
WEB = ROOT / "web"
VENV = ROOT / ".venv"
VENV_PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

# Setup saves a fingerprint of these files, so the script knows when to run again.
PACKAGE_LISTS = (RULES / "pyproject.toml", API / "pyproject.toml", WEB / "package-lock.json")
FINGERPRINT = VENV / "lifexp-setup.txt"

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
    run([VENV_PYTHON, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", 
         "-e", "./rules[dev]", "-e", "./api[dev]"], ROOT)
    run([npm(), "ci"], WEB)
    FINGERPRINT.write_text(package_fingerprint())
    print("\nSetup is finished. Next, run the tests.")


def package_fingerprint() -> str:
    return hashlib.sha256(b"".join(path.read_bytes() for path in PACKAGE_LISTS)).hexdigest()


def ensure_setup() -> None:
    if not FINGERPRINT.exists() or FINGERPRINT.read_text() != package_fingerprint():
        print("The project's packages are new or have changed, so setup is running first.\n")
        setup()


def test() -> None:
    run([VENV_PYTHON, "-m", "pytest"], RULES)
    run([VENV_PYTHON, "-m", "pytest"], API)
    run([npm(), "test"], WEB)
    print("\nAll tests passed.")


def start() -> None:
    """Run the server and the screens until one stops or the player presses Ctrl+C."""
    server = [VENV_PYTHON, "-m", "uvicorn", "--factory", "lifexp_api.app:start", "--port", "8000",
              "--log-level", "warning"]
    screens = ["node", "node_modules/vite/bin/vite.js"]
    if os.environ.get("CODESPACES") == "true":
        print("Codespaces will open LifeXP in a browser tab. If it doesn't, open the Ports tab\n"
              "and choose the globe next to LifeXP.")
    else:
        screens += ["--open"]
    print("Press Ctrl+C here to stop.")

    programs = []
    try:
        programs.append(launch(server, ROOT))
        wait_until_ready(programs[0])
        programs.append(launch(screens, WEB))
        while all(program.poll() is None for program in programs):
            time.sleep(0.5)
        message = "LifeXP stopped because of the problem shown above."
    except KeyboardInterrupt:
        message = "LifeXP stopped. Your quests are saved."
    finally:
        for program in programs:
            stop(program)
    print(f"\n{message}")


def launch(command: list, folder: Path) -> subprocess.Popen:
    return subprocess.Popen([str(part) for part in command], cwd=folder)


def wait_until_ready(server: subprocess.Popen) -> None:
    """Wait for the server to answer, so the first page doesn't open to an error."""
    while server.poll() is None:
        with socket.socket() as connection:
            if connection.connect_ex(("127.0.0.1", 8000)) == 0:
                return
        time.sleep(0.2)


def stop(program: subprocess.Popen) -> None:
    """Ctrl+C usually reaches the program too, so give it a moment to finish."""
    try:
        program.wait(timeout=3)
    except subprocess.TimeoutExpired:
        program.terminate()


COMMANDS = {"setup": setup, "test": test, "start": start}


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    if sys.argv[1] != "setup":
        ensure_setup()
    COMMANDS[sys.argv[1]]()


if __name__ == "__main__":
    main()
