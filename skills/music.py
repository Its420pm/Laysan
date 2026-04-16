import spotipy
from spotipy.oauth2 import SpotifyOAuth
import subprocess
import pygetwindow as gw
import pyautogui
import pyperclip
import time
import os
import sys
from config_devices import SPOTIFY

# Spotify credentials
CLIENT_ID = "b74511f60c79483caa06497297ebaf72"
CLIENT_SECRET = "c35483d27ef94b70b6ff19cdc24ea6e3"
REDIRECT_URI = "http://127.0.0.1:8888/callback"

SCOPE = "user-read-playback-state,user-modify-playback-state"

DEFAULT_PLAYLIST_URL = SPOTIFY.get("playlist", "https://open.spotify.com/playlist/4R3XzUbG0FcGlUL2b7JEyU?si=5906f4c68fb24e1f")

# Authorization
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    redirect_uri=REDIRECT_URI,
    scope=SCOPE,
    open_browser=True,
    cache_path=".cache"
))

SPOTIFY_PATH = SPOTIFY.get("path", r"C:\Users\%USERNAME%\AppData\Roaming\Spotify\Spotify.exe")


def _is_spotify_open() -> bool:
    return any("spotify" in t.lower() for t in gw.getAllTitles())


def _open_spotify():
    """Launch Spotify if not already running."""
    if not _is_spotify_open():
        try:
            # Try Windows start command first (works for most installations)
            subprocess.run(["start", "spotify:"], shell=True, check=True)
            print("   ⏳ Waiting for Spotify to open...")
        except:
            # Fallback to direct executable path
            try:
                path = os.path.expandvars(SPOTIFY_PATH)
                if os.path.exists(path):
                    subprocess.Popen(path)
                    print("   ⏳ Waiting for Spotify to open...")
                else:
                    print(f"   ⚠️ Spotify not found at {path}")
                    print("   Trying Windows search fallback...")
            except:
                print("   ❌ Could not launch Spotify. Please install Spotify or check the path.")
                return
        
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


def _start_minimal_playback():
    """Start playing a minimal track to create an active device."""
    _focus_spotify()
    
    # Open search bar
    pyautogui.hotkey('ctrl', 'l')
    time.sleep(0.8)
    
    # Search for a very short track to minimize disruption
    pyperclip.copy("white noise 1 second")
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(1.0)
    
    # Press Enter to search
    pyautogui.press('enter')
    time.sleep(2.0)
    
    # Tab to first result and press Enter to play
    pyautogui.press('tab')
    time.sleep(0.3)
    pyautogui.press('enter')
    time.sleep(1.0)  # Wait for playback to start
    
    # Immediately pause it so we have an active device but no sound
    pyautogui.press('space')
    time.sleep(0.5)


def _search_and_play_gui(query: str):
    """
    Uses Spotify keyboard shortcuts to search and play.
    Ctrl+L → focus search bar, type query → Enter → navigate to first result → Enter
    """
    _focus_spotify()

    # Open search bar
    pyautogui.hotkey('ctrl', 'l')
    time.sleep(0.8)

    # Clear whatever is there and type new query
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.2)
    pyperclip.copy(query)  # clipboard handles special chars
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(1.0)

    # Press Enter to search
    pyautogui.press('enter')
    time.sleep(2.0)

    # Tab to first result and press Enter to play
    pyautogui.press('tab')
    time.sleep(0.3)
    pyautogui.press('enter')
    time.sleep(0.5)


def _open_spotify_playlist(playlist_id: str):
    """Open a Spotify playlist directly in the desktop app."""
    try:
        subprocess.run(["start", f"spotify:playlist:{playlist_id}"], shell=True, check=True)
        print("   ⏳ Opening Spotify playlist...")
    except Exception:
        try:
            os.startfile(f"spotify:playlist:{playlist_id}")
            print("   ⏳ Opening Spotify playlist...")
        except Exception:
            print("   ❌ Could not open playlist directly.")
            return

    for _ in range(15):
        time.sleep(1)
        if _is_spotify_open():
            break
    time.sleep(2)


def _play_playlist_gui(playlist_url: str):
    if "open.spotify.com/playlist/" in playlist_url:
        playlist_id = playlist_url.split("playlist/")[1].split("?")[0]
        _open_spotify_playlist(playlist_id)
    else:
        try:
            os.startfile(playlist_url)
        except Exception:
            try:
                subprocess.run(["start", playlist_url], shell=True, check=True)
            except Exception:
                print("   ❌ Could not open playlist URL.")
                return

    _focus_spotify()
    time.sleep(1)
    pyautogui.press('space')
    time.sleep(1)



# Track search and playback
def play_music(query="lofi"):
    print("Searching:", query)

    # Open Spotify if not running
    _open_spotify()

    try:
        results = sp.search(q=query, type='track', limit=1)
        print("DEBUG results:", results)

        if not results['tracks']['items']:
            print("No results from API, falling back to GUI search")
            _search_and_play_gui(query)
            return "Playing now."

        track = results['tracks']['items'][0]
        track_uri = track['uri']

        devices = sp.devices()
        print("DEBUG devices:", devices)

        if not devices['devices']:
            print("No active device found. Starting minimal playback to activate device...")
            _start_minimal_playback()
            
            # Wait a moment and check again
            time.sleep(2)
            devices = sp.devices()
            print("DEBUG devices after activation:", devices)
            
            if not devices['devices']:
                print("   ⚠️ Could not activate device via API, falling back to GUI search")
                _search_and_play_gui(query)
                return "Playing now."

        device_id = devices['devices'][0]['id']
        sp.start_playback(device_id=device_id, uris=[track_uri])
        return "Playing track."

    except Exception as e:
        print(f"   ⚠️ API error: {e}")
        print("   Falling back to GUI automation...")
        _search_and_play_gui(query)
        return "Playing now."


# Playlist playback
def play_playlist(playlist_url):
    print("🎶 Opening playlist:", playlist_url)

    # Open Spotify if not running
    _open_spotify()

    try:
        if "open.spotify.com/playlist/" in playlist_url:
            playlist_id = playlist_url.split("playlist/")[1].split("?")[0]
            playlist_uri = f"spotify:playlist:{playlist_id}"
        else:
            playlist_uri = playlist_url

        devices = sp.devices()
        print("DEBUG devices:", devices)

        if not devices['devices']:
            print("   📱 No active device found. Starting minimal playback to activate device...")
            _start_minimal_playback()
            
            # Wait a moment and check again
            time.sleep(2)
            devices = sp.devices()
            print("DEBUG devices after activation:", devices)
            
            if not devices['devices']:
                print("   ⚠️ Could not activate device via API, falling back to GUI")
                _play_playlist_gui(playlist_url)
                return "Playing playlist."

        device_id = devices['devices'][0]['id']
        sp.start_playback(device_id=device_id, context_uri=playlist_uri)
        return "Playing playlist."

    except Exception as e:
        print(f"   ⚠️ API error: {e}")
        print("   Falling back to GUI automation...")
        _play_playlist_gui(playlist_url)
        return "Playing playlist."

# ── Main handler (called from router) ────────────────────────────────────────

def handle(action: dict) -> str:
    """
    Handle music commands from router.
    Expected action dict:
    {
        "type": "music",
        "action": "play",  # "play", "pause", "next", "playlist"
        "query": "song name",  # for play action
        "url": "spotify url"  # for playlist action
    }
    """
    try:
        action_type = action.get("action", "").lower()
        query = action.get("query", "")
        url = action.get("url", "")

        if action_type == "play" and query:
            return play_music(query)
        elif action_type == "playlist" and url:
            return play_playlist(url)
        elif action_type == "pause" or action_type == "resume":
            # Pause or resume via Spotify if open
            if _is_spotify_open():
                pyautogui.press('space')
                return "Paused" if action_type == "pause" else "Playing"
            return "Spotify not open"
        elif action_type == "next":
            if _is_spotify_open():
                pyautogui.hotkey('ctrl', 'right')
                return "Skipped to next track"
            return "Spotify not open"
        else:
            return "Unknown music action"
    except Exception as e:
        return f"Error: {str(e)}"


# Playback test
if __name__ == "__main__":
    print("🚀 TEST START")
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if "playlist" in arg:
            print(play_playlist(arg))
        else:
            print(play_music(arg))
    else:
        print(play_playlist(DEFAULT_PLAYLIST_URL))
    