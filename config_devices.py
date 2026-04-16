"""
Device-specific configuration for Laysan skills.
Update these paths according to your system.
"""

import os

# ────────────────────────────────────────────────────────────────────────────
# USER & SYSTEM INFO
# ────────────────────────────────────────────────────────────────────────────

# Automatically get current username
USERNAME = os.getenv("USERNAME", "YourUsername")

# ────────────────────────────────────────────────────────────────────────────
# APPLICATION PATHS
# ────────────────────────────────────────────────────────────────────────────

APPS = {
    "chrome":       os.path.expandvars(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    "spotify":      os.path.expandvars(r"C:\Users\%USERNAME%\AppData\Roaming\Spotify\Spotify.exe"),
    "telegram":     os.path.expandvars(r"C:\Users\%USERNAME%\AppData\Roaming\Telegram Desktop\Telegram.exe"),
    "whatsapp":     os.path.expandvars(r"C:\Users\%USERNAME%\AppData\Local\WhatsApp\WhatsApp.exe"),
    "steam":        os.path.expandvars(r"C:\Program Files (x86)\Steam\steam.exe"),
    "notepad":      "notepad.exe",
    "explorer":     "explorer.exe",
    "calculator":   "calc.exe",
    "settings":     "ms-settings:",
    "task manager": "taskmgr.exe",
}

# ────────────────────────────────────────────────────────────────────────────
# SPOTIFY CONFIGURATION
# ────────────────────────────────────────────────────────────────────────────

SPOTIFY = {
    "path":     APPS.get("spotify"),
    "playlist": "https://open.spotify.com/playlist/4NFCh3f04tI0LABbGROB0b?si=5873faf18dff47f3"
}

# ────────────────────────────────────────────────────────────────────────────
# STEAM CONFIGURATION
# ────────────────────────────────────────────────────────────────────────────

STEAM = {
    "path": APPS.get("steam"),
}

# ────────────────────────────────────────────────────────────────────────────
# ALARM CONFIGURATION
# ────────────────────────────────────────────────────────────────────────────

ALARMS = {
    "file":     "alarms.json",
    "mp3":      "alarm.mp3",
}

# ────────────────────────────────────────────────────────────────────────────
# ASSETS & CACHE PATHS
# ────────────────────────────────────────────────────────────────────────────

PATHS = {
    "assets":   os.path.join(os.path.dirname(__file__), "assets"),
    "cache":    os.path.join(os.path.dirname(__file__), ".cache"),
    "models":   os.path.join(os.path.dirname(__file__), "models"),
}

# ────────────────────────────────────────────────────────────────────────────
# VERIFICATION FUNCTION
# ────────────────────────────────────────────────────────────────────────────

def verify_paths():
    """Check which apps are available on this system."""
    print("\n📋 Checking installed applications...")
    print(f"   👤 Username: {USERNAME}")
    print("\n   Status:")
    
    for app_name, path in APPS.items():
        if path.startswith("ms-") or path.endswith(".exe"):
            exists = os.path.exists(path) if not path.startswith("ms-") else True
            status = "✅" if exists else "❌"
            print(f"   {status} {app_name}: {path}")
    
    print()

if __name__ == "__main__":
    verify_paths()
