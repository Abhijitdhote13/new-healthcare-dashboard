"""
Starts the Operation Night Shift dashboard.
You don't run this file yourself: double-click START_DASHBOARD (Windows)
or START_DASHBOARD_mac.command (Mac) and it runs this for you.

What it does:
  1. checks Python is new enough
  2. checks database_login.txt is filled in
  3. the first time only: installs what the dashboard needs (2-5 minutes)
  4. starts the dashboard and opens it in your browser
"""
import hashlib
import os
import socket
import subprocess
import sys
import time
import venv
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENV = HERE / ".venv"
LOGIN = HERE / "database_login.txt"
PORT = 8501
URL = f"http://localhost:{PORT}"
WINDOWS = os.name == "nt"


def say(text=""):
    print(text, flush=True)


def stop(text):
    say()
    say("  " + text.replace("\n", "\n  "))
    say()
    try:
        input("  Press Enter to close this window...")
    except EOFError:
        pass
    sys.exit(1)


def open_in_text_editor(path):
    try:
        if WINDOWS:
            os.startfile(path)  # opens in Notepad
        elif sys.platform == "darwin":
            subprocess.run(["open", "-e", str(path)])  # opens in TextEdit
    except Exception:
        pass


def login_is_filled():
    if not LOGIN.exists():
        return False
    values = {}
    for line in LOGIN.read_text(encoding="utf-8-sig").splitlines():
        key, sep, value = line.partition("=")
        if sep and not key.strip().startswith("#"):
            values[key.strip()] = value.strip()
    needed = ["DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD"]
    return all(values.get(k) and not values[k].upper().startswith("TYPE") for k in needed)


def port_is_open():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def venv_python():
    return VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")


def install_if_needed():
    req = HERE / "requirements.txt"
    stamp = VENV / "installed.txt"
    wanted = hashlib.sha256(req.read_bytes()).hexdigest()
    if venv_python().exists() and stamp.exists() and stamp.read_text().strip() == wanted:
        return
    say("  First-time setup: installing what the dashboard needs.")
    say("  This takes 2-5 minutes and needs internet. Please wait...")
    say()
    if not venv_python().exists():
        venv.create(VENV, with_pip=True)
    result = subprocess.run(
        [str(venv_python()), "-m", "pip", "install", "--disable-pip-version-check",
         "--quiet", "-r", str(req)],
        cwd=HERE,
    )
    if result.returncode != 0:
        stop("The install did not finish. Usually this means no internet,\n"
             "or the office network is blocking downloads.\n"
             "Check your connection (a phone hotspot works), then double-click START_DASHBOARD again.")
    stamp.write_text(wanted)
    say("  Setup finished.")
    say()


def main():
    say()
    say("  ===============================================")
    say("   Operation Night Shift dashboard")
    say("  ===============================================")
    say()

    if sys.version_info < (3, 11):
        stop(f"This computer has Python {sys.version.split()[0]}, which is too old.\n"
             "Install a newer Python (Step 1 of the guide), then try again.")

    if not login_is_filled():
        open_in_text_editor(LOGIN)
        stop("Please add your database login first.\n"
             "database_login.txt is now open: type your host, port, user and password\n"
             "after the = signs, save it, close it, then double-click START_DASHBOARD again.")

    if port_is_open():
        say("  The dashboard is already running. Opening it in your browser...")
        webbrowser.open(URL)
        time.sleep(2)
        return

    install_if_needed()

    say("  Starting the dashboard...")
    proc = subprocess.Popen(
        [str(venv_python()), "-m", "streamlit", "run", "app.py",
         "--server.headless=true", f"--server.port={PORT}",
         "--browser.gatherUsageStats=false"],
        cwd=HERE,
    )
    for _ in range(180):  # wait up to 90 seconds
        if port_is_open():
            break
        if proc.poll() is not None:
            stop("The dashboard stopped unexpectedly. Take a photo of this window\n"
                 "and send it to your instructor.")
        time.sleep(0.5)
    else:
        stop("The dashboard is taking too long to start. Close this window and try again.")

    webbrowser.open(URL)
    say()
    say(f"  The dashboard is open in your browser: {URL}")
    say("  Keep this window open while you work.")
    say("  To stop the dashboard, close this window.")
    say()
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()


if __name__ == "__main__":
    main()
