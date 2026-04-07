import subprocess
import os
import time
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# ── App registry ──────────────────────────────────────────────────────────────
# Add any app you want Laysan to open here

APPS = {
    "chrome":       r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "firefox":      r"C:\Program Files\Mozilla Firefox\firefox.exe",
    "spotify":      r"C:\Users\%USERNAME%\AppData\Roaming\Spotify\Spotify.exe",
    "telegram":     r"C:\Users\%USERNAME%\AppData\Roaming\Telegram Desktop\Telegram.exe",
    "whatsapp":     r"C:\Users\%USERNAME%\AppData\Local\WhatsApp\WhatsApp.exe",
    "steam":        r"C:\Program Files (x86)\Steam\steam.exe",
    "notepad":      "notepad.exe",
    "explorer":     "explorer.exe",
    "calculator":   "calc.exe",
    "settings":     "ms-settings:",        # Windows Settings
    "task manager": "taskmgr.exe",
}


# ── Volume control via pycaw ──────────────────────────────────────────────────

def _get_volume_interface():
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))

def volume_up(step: float = 0.1) -> str:
    vol = _get_volume_interface()
    current = vol.GetMasterVolumeLevelScalar()
    vol.SetMasterVolumeLevelScalar(min(1.0, current + step), None)
    return f"Volume up — now at {int(min(1.0, current + step) * 100)}%."

def volume_down(step: float = 0.1) -> str:
    vol = _get_volume_interface()
    current = vol.GetMasterVolumeLevelScalar()
    vol.SetMasterVolumeLevelScalar(max(0.0, current - step), None)
    return f"Volume down — now at {int(max(0.0, current - step) * 100)}%."

def volume_set(percent: int) -> str:
    vol = _get_volume_interface()
    vol.SetMasterVolumeLevelScalar(max(0.0, min(1.0, percent / 100)), None)
    return f"Volume set to {percent}%."

def volume_mute() -> str:
    vol = _get_volume_interface()
    vol.SetMute(1, None)
    return "Muted."

def volume_unmute() -> str:
    vol = _get_volume_interface()
    vol.SetMute(0, None)
    return "Unmuted."


# ── App launcher ──────────────────────────────────────────────────────────────

def open_app(app_name: str) -> str:
    app_name = app_name.lower().strip()
    path = APPS.get(app_name)

    if path:
        expanded = os.path.expandvars(path)
        if path.startswith("ms-"):           # Windows URI scheme
            os.startfile(expanded)
        else:
            subprocess.Popen(expanded)
        return f"Opening {app_name}."

    # Fallback: Windows search
    pyautogui.hotkey('win')
    time.sleep(0.8)
    pyautogui.write(app_name, interval=0.05)
    time.sleep(1)
    pyautogui.press('enter')
    return f"Searching for {app_name} and opening it."


# ── System actions ────────────────────────────────────────────────────────────

def take_screenshot() -> str:
    os.makedirs("screenshots", exist_ok=True)
    filename = f"screenshots/screenshot_{int(time.time())}.png"
    pyautogui.screenshot(filename)
    return f"Screenshot saved as {filename}."

def lock_screen() -> str:
    pyautogui.hotkey('win', 'l')
    return "Screen locked."

def show_desktop() -> str:
    pyautogui.hotkey('win', 'd')
    return "Showing desktop."

def open_file(path: str) -> str:
    if os.path.exists(path):
        os.startfile(path)
        return f"Opened {os.path.basename(path)}."
    return f"File not found: {path}"


# ── Main handler (called from main.py) ───────────────────────────────────────

def handle_desktop(d: dict) -> str:
    action = d.get("action", "").lower()
    app    = d.get("app", "")
    value  = d.get("value", "")

    if action == "open":
        return open_app(app)

    elif action == "volume":
        if value == "up":       return volume_up()
        elif value == "down":   return volume_down()
        elif value == "mute":   return volume_mute()
        elif value == "unmute": return volume_unmute()
        elif str(value).isdigit():
            return volume_set(int(value))

    elif action == "screenshot":
        return take_screenshot()

    elif action == "lock":
        return lock_screen()

    elif action == "desktop":
        return show_desktop()

    return f"Desktop action '{action}' not recognized."