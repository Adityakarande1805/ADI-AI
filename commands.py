"""Only these actions can be selected by a transcript."""
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus
import os
import re
import subprocess
import webbrowser

APPS = {"calculator": "calc.exe", "notepad": "notepad.exe",
        "file explorer": "explorer.exe", "paint": "mspaint.exe"}
SITES = {"github": "https://github.com/", "youtube": "https://www.youtube.com/",
         "google": "https://www.google.com/"}


def plan(text):
    raw = " ".join(text.split()).strip(" .?!")
    raw = re.sub(r"^(?:hey adi[, ]+)?(?:please )?", "", raw, flags=re.I)
    phrase = raw.casefold().replace("git hub", "github")
    if phrase in ("time", "what time is it", "tell me the time"):
        return "time", ""
    if phrase in ("date", "what is today's date", "what day is it"):
        return "date", ""
    if phrase.startswith("open "):
        name = phrase[5:]
        if name in APPS:
            return "app", name
        if name in SITES:
            return "web", SITES[name]
        if name in ("downloads", "documents", "desktop"):
            return "folder", name.title()
    if phrase.startswith("search for ") and len(raw) <= 250:
        return "web", "https://www.google.com/search?q=" + quote_plus(raw[11:])
    return "unknown", ""


def run(action, value):
    if action == "time":
        return datetime.now().strftime("It is %I:%M %p.")
    if action == "date":
        return datetime.now().strftime("Today is %A, %d %B %Y.")
    if action == "app":
        windows = Path(os.environ["SystemRoot"])
        base = windows if value == "file explorer" else windows / "System32"
        subprocess.Popen([str(base / APPS[value])])
        return "Requested " + value + "."
    if action == "folder":
        folder = Path.home() / value
        if not folder.is_dir():
            return "I couldn't find that folder in your home directory."
        os.startfile(str(folder))
        return "Opening " + value + "."
    if action == "web":
        if not webbrowser.open(value):
            return "Could not open the default browser."
        return "Sent the request to your browser."
    return "Command unavailable. Try Open Calculator or What time is it?"
