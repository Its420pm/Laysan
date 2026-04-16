import subprocess
import pyautogui
import time
import os
from config_devices import STEAM

STEAM_PATH = STEAM.get("path", r"C:\Program Files (x86)\Steam\steam.exe")

GAME_KEYWORDS = {
    "minecraft":   "Minecraft",
    "valorant":    "VALORANT",
    "cs":          "Counter-Strike",
    "csgo":        "Counter-Strike",
    "gta":         "Grand Theft Auto",
    "fortnite":    "Fortnite",
    "cyberpunk":   "Cyberpunk 2077",
    "witcher":     "The Witcher",
}


def launch_steam():
    """Open Steam normally without Big Picture."""
    steam_path = os.path.expandvars(STEAM_PATH)
    
    try:
        if os.path.exists(steam_path):
            subprocess.Popen([steam_path])
            time.sleep(5)
            return "Steam is open. Ready when you are."
        else:
            # Fallback: use cmd to start steam
            subprocess.Popen("start steam://", shell=True)
            time.sleep(5)
            return "Steam started. Ready when you are."
    except Exception as e:
        return f"Failed to launch Steam: {str(e)}"


def launch_steam_big_picture():
    """Open Steam in Big Picture mode (TV/controller-friendly fullscreen UI)."""
    steam_path = os.path.expandvars(STEAM_PATH)
    
    try:
        if os.path.exists(steam_path):
            subprocess.Popen([steam_path, "-bigpicture"])
            time.sleep(6)
            return "Steam is open in Big Picture mode. Grab your controller!"
        else:
            # Fallback: use protocol handler
            subprocess.Popen("start steam://", shell=True)
            time.sleep(6)
            return "Steam started. Use Big Picture mode!"
    except Exception as e:
        return f"Failed to launch Steam Big Picture: {str(e)}"


def launch_game(game_name: str) -> str:
    """
    Search for a game by keyword and launch it through Steam.
    Uses steam://rungameid/ protocol if game ID is known,
    otherwise opens Big Picture and lets user pick.
    """
    game_name = game_name.lower().strip()

    # Known Steam App IDs for quick launch
    STEAM_IDS = {
        "minecraft":  None,          # not on Steam, handle separately
        "valorant":   None,          # Riot launcher
        "cs":         "730",
        "csgo":       "730",
        "gta":        "271590",
        "cyberpunk":  "1091500",
        "witcher":    "292030",
    }

    steam_id = STEAM_IDS.get(game_name)

    if steam_id:
        subprocess.Popen(f"start steam://rungameid/{steam_id}", shell=True)
        return f"Launching game via Steam. Get ready!"

    # Fallback: open Big Picture and search
    launch_steam_big_picture()
    time.sleep(2)

    # Type game name in Steam search
    pyautogui.hotkey('ctrl', 'f')
    time.sleep(0.5)
    pyautogui.write(game_name, interval=0.05)
    return f"Steam is open. I searched for {game_name} — select it and press play!"


def enable_do_not_disturb() -> str:
    """Silence Windows notifications during gaming."""
    try:
        # Use Windows registry to enable Focus Assist
        # Focus Assist state: 0=Off, 1=Priority, 2=Alarms only
        os.system("reg add \"HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced\" /v \"EnableFocusAssistButton\" /t REG_DWORD /d 1 /f")
        return "Do Not Disturb is on."
    except:
        return "Couldn't enable DND, but let's play!"


def activate_game_mode(command: str) -> str:
    """
    Called by brain.py when user says something like:
    'I wanna play', 'let's game', 'open [game name]'
    """
    command = command.lower()

    if "steam" in command:
        launch_steam()
        return "Steam ready."

    # Detect specific game
    for keyword, full_name in GAME_KEYWORDS.items():
        if keyword in command:
            enable_do_not_disturb()
            launch_game(keyword)
            return f"Loading {keyword}."

    # Generic: just open Steam Big Picture
    enable_do_not_disturb()
    launch_steam_big_picture()
    return "Game mode on."


# ── Wrapper for router ────────────────────────────────────────────────────────

def handle(action: dict) -> str:
    """Handle game mode commands from router"""
    command = action.get("command", "")
    if not command:
        return "No game command provided"
    return activate_game_mode(command)