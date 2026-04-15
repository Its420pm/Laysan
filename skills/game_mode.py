import subprocess
import pyautogui
import time
import os

STEAM_PATH = r"C:\Program Files (x86)\Steam\steam.exe"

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
    if not os.path.exists(STEAM_PATH):
        pyautogui.hotkey('win')
        time.sleep(0.8)
        pyautogui.write("Steam", interval=0.05)
        time.sleep(1)
        pyautogui.press('enter')
        time.sleep(5)
    else:
        subprocess.Popen([STEAM_PATH])
        time.sleep(5)

    return "Steam is open. Ready when you are."


def launch_steam_big_picture():
    """Open Steam in Big Picture mode (TV/controller-friendly fullscreen UI)."""
    if not os.path.exists(STEAM_PATH):
        # Try to find Steam via Windows search fallback
        pyautogui.hotkey('win')
        time.sleep(0.8)
        pyautogui.write("Steam", interval=0.05)
        time.sleep(1)
        pyautogui.press('enter')
        time.sleep(5)
    else:
        subprocess.Popen([STEAM_PATH, "-bigpicture"])
        time.sleep(6)

    return "Steam is open in Big Picture mode. Grab your controller!"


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
    # Toggle Focus Assist via Action Center
    pyautogui.hotkey('win', 'a')
    time.sleep(0.8)
    # Click "Focus assist" button (2nd click = Priority only, 3rd = Alarms only)
    focus_btn = pyautogui.locateOnScreen(
        "assets/screenshots/focus_assist.png", confidence=0.7
    )
    if focus_btn:
        pyautogui.click(pyautogui.center(focus_btn))
    pyautogui.hotkey('win', 'a')   # close Action Center
    return "Do Not Disturb is on. No interruptions!"


def activate_game_mode(command: str) -> str:
    """
    Called by brain.py when user says something like:
    'I wanna play', 'let's game', 'open [game name]'
    """
    command = command.lower()

    if "steam" in command:
        return launch_steam()

    # Detect specific game
    for keyword, full_name in GAME_KEYWORDS.items():
        if keyword in command:
            dnd = enable_do_not_disturb()
            result = launch_game(keyword)
            return f"{dnd} {result}"

    # Generic: just open Steam Big Picture
    dnd = enable_do_not_disturb()
    result = launch_steam_big_picture()
    return f"{dnd} {result} Choose your game!"