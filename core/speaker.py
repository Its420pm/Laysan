import threading

try:
    import pyttsx3
except ModuleNotFoundError:
    pyttsx3 = None

# ── Engine setup ─────────────────────────────────────────────────────────────
_engine = None
if pyttsx3 is not None:
    try:
        _engine = pyttsx3.init()
    except Exception as exc:
        _engine = None
        print(f"[speaker] could not initialize pyttsx3: {exc}")


def _configure_voice():
    if _engine is None:
        return

    voices = _engine.getProperty('voices')

    # Try to find a female English voice
    for voice in voices:
        if "female" in voice.name.lower() or "zira" in voice.name.lower():
            _engine.setProperty('voice', voice.id)
            break
    else:
        # fallback: just use first available voice
        if voices:
            _engine.setProperty('voice', voices[0].id)

    _engine.setProperty('rate', 175)      # words per minute (160–200 feels natural)
    _engine.setProperty('volume', 0.95)   # 0.0 – 1.0

_configure_voice()

# ── Public functions ──────────────────────────────────────────────────────────

def speak(text: str):
    """Speak text out loud. Blocks until finished."""
    print(f"Lyaysan: {text}")
    if _engine is None:
        return
    _engine.say(text)
    _engine.runAndWait()


def speak_async(text: str):
    """Speak without blocking the main thread."""
    thread = threading.Thread(target=speak, args=(text,), daemon=True)
    thread.start()


def set_rate(rate: int):
    """Change speaking speed. Default is 175."""
    if _engine is None:
        return
    _engine.setProperty('rate', rate)


def set_volume(volume: float):
    """Change volume. 0.0 to 1.0."""
    if _engine is None:
        return
    _engine.setProperty('volume', max(0.0, min(1.0, volume)))