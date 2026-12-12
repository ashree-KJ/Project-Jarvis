
import re
import subprocess
import webbrowser
from urllib.parse import quote_plus
import pyautogui


APPS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "chrome": ["cmd", "/c", "start", "", "chrome"],
    "vscode": ["cmd", "/c", "start", "", "code"],
    "file explorer": ["explorer.exe"],
}

WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "gmail": "https://mail.google.com",
    "chatgpt": "https://chatgpt.com",
}


def clean_command(command):
    command = command.lower().strip()
    command = re.sub(r"[^\w\s]", "", command)

    command = re.sub(
        r"^(jarvis\s+)?(please\s+)?(can you\s+)?",
        "",
        command
    )

    return command.strip()


def open_app(name):
    try:
        subprocess.Popen(APPS[name])
        return f"Opening {name}."
    except Exception as error:
        return f"Could not open {name}: {error}"


def open_website(name):
    webbrowser.open(WEBSITES[name])
    return f"Opening {name}."


def handle_command(command):

    command = clean_command(command)

    # Open applications
    for app in APPS:
        if re.search(
            rf"\b(open|launch|start)\s+(the\s+)?{re.escape(app)}\b",
            command
        ):
            return open_app(app)

    # Open websites
    for site in WEBSITES:
        if re.search(
            rf"\b(open|visit|go to)\s+(the\s+)?{site}\b",
            command
        ):
            return open_website(site)

    # YouTube search
    match = re.search(
        r"(?:search|find)\s+(?:youtube\s+for|on youtube for|for)\s+(.+)",
        command
    )

    if match and "youtube" in command:
        query = match.group(1).strip()
        webbrowser.open(
            "https://www.youtube.com/results?search_query="
            + quote_plus(query)
        )
        return f"Searching YouTube for {query}."

    # Google search
    match = re.search(
        r"(?:search google for|google search for|search for)\s+(.+)",
        command
    )

    if match:
        query = match.group(1).strip()
        webbrowser.open(
            "https://www.google.com/search?q=" + quote_plus(query)
        )
        return f"Searching Google for {query}."

    # Volume control
    if any(x in command for x in [
        "increase volume", "volume up", "turn volume up"
    ]):
        pyautogui.press("volumeup")
        return "Volume increased."

    if any(x in command for x in [
        "decrease volume", "volume down", "turn volume down"
    ]):
        pyautogui.press("volumedown")
        return "Volume decreased."

    if any(x in command for x in [
        "mute volume", "mute the volume", "mute"
    ]):
        pyautogui.press("volumemute")
        return "Volume mute toggled."

    # YouTube playback
    if any(x in command for x in [
        "pause video", "pause youtube", "play video", "play youtube"
    ]):
        pyautogui.press("k")
        return "Play or pause command sent."

    return None


import subprocess
import pyautogui


def activate_routine(command):
    command = command.lower().strip()

    if "study mode" in command:
        subprocess.Popen(["notepad.exe"])
        return "Study mode activated. Let's focus on learning."

    if "gaming mode" in command:
        pyautogui.press("volumeup")
        return "Gaming mode activated. Enjoy your game."

    if "night mode" in command:
        return "Night mode activated. Take it easy."

    if "focus mode" in command:
        return "Focus mode activated. Avoid distractions."

    return None
