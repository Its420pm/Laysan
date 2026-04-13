import subprocess
import pyautogui
import pygetwindow as gw
import pyperclip
import time
import os

SPOTIFY_PATH = r"C:\Users\Lenovo\AppData\Roaming\Spotify\Spotify.exe"

# ── Genre → search query map ──────────────────────────────────────────────────
# These are what get typed into Spotify's search bar.
# Add more as you like.

GENRE_QUERIES = {
    "lofi":        "lofi hip hop",
    "chill":       "chill vibes playlist",
    "sad":         "sad songs playlist",
    "happy":       "happy hits playlist",
    "hype":        "hype workout playlist",
    "sleep":       "sleep music peaceful",
    "focus":       "focus deep work playlist",
    "jazz":        "jazz classics playlist",
    "pop":         "top pop hits playlist",
    "rap":         "rap hits playlist",
    "rock":        "rock classics playlist",
    "classical":   "classical music playlist",
    "arabic":      "arabic hits playlist",
    "turkish":     "turkish pop playlist",
    "russian":     "russian hits playlist",
    "kazakh":      "kazakh music playlist",
}


# ── Core helpers ──────────────────────────────────────────────────────────────

def _is_spotify_open() -> bool:
    return any("spotify" in t.lower() for t in gw.getAllTitles())


def _open_spotify():
    """Launch Spotify if not already running."""
    if not _is_spotify_open():
        path = os.path.expandvars(SPOTIFY_PATH)
        subprocess.Popen(path)
        print("   ⏳ Waiting for Spotify to open...")
        # Wait up to 15 seconds for window to appear
        for _ in range(15):
            time.sleep(1)
            if _is_spotify_open():
                break
        time.sleep(2)   # extra settle time after window appears


def _focus_spotify():
    """Bring Spotify window to front."""
    windows = gw.getWindowsWithTitle("Spotify")
    if windows:
        win = windows[0]
        win.restore()
        win.activate()
        time.sleep(0.8)


def _search_and_play(query: str):
    """
    Uses Spotify keyboard shortcuts to search and play.
    Ctrl+L  → focus search bar
    type query → Enter → navigate to first result → Enter
    """
    _focus_spotify()

    # Open search bar
    pyautogui.hotkey('ctrl', 'l')
    time.sleep(0.8)

    # Clear whatever is there and type new query
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.2)
    pyperclip.copy(query)             # clipboard handles Cyrillic / special chars
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(1.0)

    # Press Enter to search
    pyautogui.press('enter')
    time.sleep(2.0)

    # Tab to first result and press Enter to play
    # Spotify focuses the first playlist/result after a short wait
    pyautogui.press('tab')
    time.sleep(0.3)
    pyautogui.press('enter')
    time.sleep(0.5)


# ── Public functions ──────────────────────────────────────────────────────────

def play(query: str) -> str:
    """
    Open Spotify and play music matching the query.
    Query can be a genre keyword, artist name, song name, or mood.
    """
    # Map genre keywords to better search terms
    query_lower = query.lower().strip()
    search_term = GENRE_QUERIES.get(query_lower, query)

    print(f"   🎵 Searching Spotify for: '{search_term}'")

    _open_spotify()
    _search_and_play(search_term)

    return f"Playing {search_term} on Spotify."


def pause_resume() -> str:
    """Toggle play/pause with Space."""
    _focus_spotify()
    pyautogui.press('space')
    return "Toggled play/pause."


def skip() -> str:
    """Skip to next track."""
    _focus_spotify()
    pyautogui.hotkey('ctrl', 'right')
    return "Skipped to next track."


def previous() -> str:
    """Go back to previous track."""
    _focus_spotify()
    pyautogui.hotkey('ctrl', 'left')
    return "Going back."


def volume_up() -> str:
    _focus_spotify()
    pyautogui.hotkey('ctrl', 'up')
    return "Spotify volume up."


def volume_down() -> str:
    _focus_spotify()
    pyautogui.hotkey('ctrl', 'down')
    return "Spotify volume down."


# ── Main handler (called from main.py) ───────────────────────────────────────

def handle_music(d: dict) -> str:
    action = d.get("action", "").lower()
    query  = d.get("query", "")

    if action == "play":        return play(query)
    elif action == "pause":     return pause_resume()
    elif action == "resume":    return pause_resume()
    elif action == "skip":      return skip()
    elif action == "previous":  return previous()
    elif action == "volume_up": return volume_up()
    elif action == "volume_down": return volume_down()

    return f"Music action '{action}' not recognized."