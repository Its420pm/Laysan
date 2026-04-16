import pyautogui
import pygetwindow as gw
import pyperclip
import subprocess
import time
import os
from config_devices import APPS

pyautogui.PAUSE = 0.5          # small delay between actions — more reliable
pyautogui.FAILSAFE = True      # move mouse to top-left corner to abort

# ── App launch paths ──────────────────────────────────────────────────────
# Loaded from config_devices.py for portability

def open_app(app_name: str) -> bool:
    """Open an application by name. Returns True if launched."""
    app_name = app_name.lower().strip()

    # Check if already open
    windows = gw.getAllTitles()
    for title in windows:
        if app_name in title.lower():
            win = gw.getWindowsWithTitle(title)[0]
            win.activate()
            time.sleep(1)
            return True

    # Launch it from config
    path = APPS.get(app_name)
    if path:
        expanded = os.path.expandvars(path) if isinstance(path, str) else path
        if os.path.exists(expanded):
            subprocess.Popen(expanded)
            time.sleep(3)
            return True

    # Fallback: try Windows search
    pyautogui.hotkey('win')
    time.sleep(0.8)
    pyautogui.write(app_name, interval=0.05)
    time.sleep(1)
    pyautogui.press('enter')
    time.sleep(3)
    return True


def find_and_click_text(text: str, confidence=0.7) -> bool:
    """
    Find text on screen using image recognition.
    Takes a screenshot, locates the text region, clicks it.
    Falls back to pyautogui.locateOnScreen with a saved reference image.
    """
    try:
        location = pyautogui.locateOnScreen(
            f"assets/screenshots/{text.lower().replace(' ', '_')}.png",
            confidence=confidence
        )
        if location:
            pyautogui.click(pyautogui.center(location))
            time.sleep(0.5)
            return True
    except Exception:
        pass
    return False


def search_in_app(query: str):
    """Press Ctrl+F or Ctrl+K to open in-app search, type query, press Enter."""
    pyautogui.hotkey('ctrl', 'f')
    time.sleep(0.5)
    pyautogui.write(query, interval=0.04)
    time.sleep(0.8)
    pyautogui.press('enter')
    time.sleep(1)


def type_and_send(message: str):
    """Click the active input area, type message, press Enter to send."""
    pyautogui.click()          # click wherever focus currently is
    time.sleep(0.3)
    pyperclip.copy(message)    # use clipboard to handle Unicode / Cyrillic
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.3)
    pyautogui.press('enter')


def execute_task(parsed: dict) -> str:
    """
    Quick execution without verbose feedback.
    """
    app     = parsed.get("app", "")
    action  = parsed.get("action", "")
    target  = parsed.get("target", "")
    content = parsed.get("content", "")

    # Step 1: open the app
    open_app(app)

    # Step 2: find the contact / item
    if target:
        search_in_app(target)
        time.sleep(1)
        pyautogui.press('enter')
        time.sleep(1)

    # Step 3: perform the action
    if action == "message" and content:
        screen_w, screen_h = pyautogui.size()
        pyautogui.click(screen_w // 2, int(screen_h * 0.93))
        time.sleep(0.4)
        type_and_send(content)
        return f"Message sent."

    elif action == "open":
        return f"Opened."

    elif action == "click":
        find_and_click_text(target)
        return f"Clicked."

    return "Done."


# ── Wrapper for router ────────────────────────────────────────────────────────

def handle(action: dict) -> str:
    """Handle screen control commands from router"""
    try:
        return execute_task(action)
    except Exception as e:
        return f"Error: {str(e)}"