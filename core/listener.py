# -*- coding: utf-8 -*-
import os
import json
import queue
import time
import sounddevice as sd
from dotenv import load_dotenv
from vosk import Model, KaldiRecognizer, SetLogLevel

# Load environment variables from .env
load_dotenv()

SetLogLevel(-1)  # suppress Vosk internal logs

# ── Config ─────────────────────────────────────────────────────────────────────

WAKE_WORD   = "laysan"   # primary trigger (works in both EN and RU)
SAMPLE_RATE = 16000
BLOCK_SIZE  = 4000       # 250ms chunks — faster response than 8000
MIC_INDEX   = None       # None = system default

MODELS = {
    "en": "models/vosk-model-en-us-0.22",
    "ru": "models/vosk-model-ru-0.10",
}

PRIMARY_LANG   = "ru" # English as primary language
FALLBACK_LANGS = ["en"]

# ── All wake word variations ───────────────────────────────────────────────────
# Everything Vosk might hear when user says "Laysan" or "Ляйсан".
# Covers phonetic variations, mishearings, and accent differences.
# English + Russian variants for maximum compatibility.

WAKE_TRIGGERS = [
    # English variations
    "laysan", "laisan", "layzan", "lesan", "lasan",
    "laison", "leeson", "lesen", "lesson", "lessen",
    "lason", "lowsan", "losan", "lysan", "leysan",
    "lie it", "lie sans",
    
    # Russian variants (Cyrillic)
    "ляйсан", "лейсан", "лаисан", "лясан", "лейсен",
    "ляйсен", "лайсан", "лайсен", "ласан", "мейсон","джейсон",
    "дайсон",
    
    # Russian in Latin (transliteration/mishearing)
    "lyasan", "lyisan", "lyesan", "leesan", 
    "lyessan", "liasan", "leasan",
]

# Restricted grammar for wake word listening.
# Vosk only considers these words — makes recognition much faster and accurate.
WAKE_GRAMMAR = json.dumps(WAKE_TRIGGERS + ["[unk]"])


# ── Model loader ───────────────────────────────────────────────────────────────

_loaded_models: dict[str, Model] = {}


def _load_model(lang: str) -> Model | None:
    if lang in _loaded_models:
        return _loaded_models[lang]

    path = MODELS.get(lang)
    if not path:
        print(f"  [WARN] No path configured for '{lang}' model.")
        return None
    if not os.path.exists(path):
        print(f"  [WARN] Model folder not found: '{path}'")
        print(f"       Download from alphacephei.com/vosk/models and extract to models/")
        return None

    print(f"  📦  Loading '{lang}' model — this takes a few seconds...")
    model = Model(path)
    _loaded_models[lang] = model
    print(f"  [OK] '{lang}' model ready.")
    return model


def load_all_models():
    """Preload all models at startup so first listen is instant."""
    print("\n  ── Loading speech models ──")
    _load_model(PRIMARY_LANG)
    for lang in FALLBACK_LANGS:
        _load_model(lang)
    print("  ── Models ready ──\n")


# ── Audio queue ────────────────────────────────────────────────────────────────

_audio_queue: queue.Queue = queue.Queue()


def _audio_callback(indata, frames, time_info, status):
    """Sounddevice callback — runs in audio thread."""
    if status:
        print(f"  [WARN] Audio: {status}")
    _audio_queue.put(bytes(indata))


def _clear_queue():
    """Flush stale audio so commands don't include old sound."""
    while not _audio_queue.empty():
        try:
            _audio_queue.get_nowait()
        except queue.Empty:
            break


def _open_mic() -> sd.RawInputStream:
    return sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        device=MIC_INDEX,
        dtype="int16",
        channels=1,
        callback=_audio_callback,
    )


# ── Phonetic matcher ───────────────────────────────────────────────────────────

def _sounds_like_wake_word(text: str) -> bool:
    """
    Returns True if transcribed text contains the wake word
    or any known phonetic variation of it.

    Works for both English "Laysan" and Russian "Ляйсан".

    Three layers of matching for robustness:
    1. Exact trigger list match (strict) — handles all variants
    2. Phonetic heuristic (catches new variations)
    3. Configured WAKE_WORD presence fallback
    """
    text = text.lower().strip()
    if not text or text == "[unk]":
        return False

    # Layer 1 — exact trigger list (most reliable)
    # Includes both English and Russian variants
    for trigger in WAKE_TRIGGERS:
        if trigger in text:
            print(f"  [MATCH] '{trigger}' detected in '{text}'")
            return True

    # Layer 2 — phonetic heuristic
    for word in text.split():
        word_len = len(word)
        if 4 <= word_len <= 10:  # "laysan" is 6 chars, "ляйсан" is 6 chars
            # English pattern: starts with L
            if word[0] in ["l", "л"]:
                # Must end with consonant
                consonants = ["n", "m", "ng", "d", "t", "s", "z", "н", "м", "д", "т", "с", "з"]
                if word[-1] not in consonants:
                    continue
                
                # Must have vowel
                vowels = ["a", "e", "i", "o", "u", "а", "е", "и", "о", "у", "ы", "я", "ё", "й"]
                if not any(v in word for v in vowels):
                    continue
                
                # Key: S/Z must be in latter half
                has_s_or_z_late = any(
                    word.find(c) > word_len / 2.5 
                    for c in ["s", "z", "с", "з"]
                )
                
                if has_s_or_z_late:
                    print(f"  [PHONETIC] '{word}' (similar to 'Laysan'/'Ляйсан')")
                    return True

    # Layer 3 — direct WAKE_WORD match (fallback)
    if WAKE_WORD in text:
        return True

    return False


# ── Recognizer factory ─────────────────────────────────────────────────────────

def _make_recognizer(lang: str, use_grammar: bool = False) -> KaldiRecognizer | None:
    model = _load_model(lang)
    if not model:
        return None

    rec = KaldiRecognizer(model, SAMPLE_RATE)
    rec.SetWords(True)

    if use_grammar:
        rec.SetGrammar(WAKE_GRAMMAR)

    return rec


# ── Wake word listener ─────────────────────────────────────────────────────────

def listen_for_wake_word() -> bool:
    """
    Streams mic audio through Vosk continuously — fully offline.
    Uses restricted grammar so Vosk only considers wake word variants.
    Shows partial transcripts in real time.

    Returns True when wake word (or phonetic match) is detected.
    Runs forever — no timeout, no reconnection needed (unlike Google Cloud).
    """
    # Use grammar-restricted recognizer for wake word — much more accurate
    rec = _make_recognizer(PRIMARY_LANG, use_grammar=True)
    if not rec:
        print("  [ERROR] Cannot start listener — model not loaded.")
        return False

    print(f"  [LISTEN] Offline listening... say 'Laysan' to wake me up")
    _clear_queue()

    with _open_mic():
        while True:
            try:
                data = _audio_queue.get(timeout=0.5)

                if rec.AcceptWaveform(data):
                    # Full utterance
                    result = json.loads(rec.Result())
                    text   = result.get("text", "").strip().lower()

                    if text:
                        print(f"  [HEARD] heard: '{text}'")
                        if _sounds_like_wake_word(text):
                            _clear_queue()
                            return True

                else:
                    # Partial — show live on same line
                    partial = json.loads(
                        rec.PartialResult()
                    ).get("partial", "").strip()
                    if partial:
                        print(f"  ·   '{partial}'          ", end="\r")

            except queue.Empty:
                pass

            except KeyboardInterrupt:
                print("\n  Stopped.")
                return False

            except Exception as e:
                print(f"\n  [ERROR] Wake word error: {e}")
                time.sleep(0.5)
                # Rebuild recognizer and keep going
                rec = _make_recognizer(PRIMARY_LANG, use_grammar=True)
                if not rec:
                    return False


# ── Command listener ───────────────────────────────────────────────────────────

def listen_for_command(
    timeout: int   = 10,
    silence_limit: float = 1.5,
) -> str | None:
    """
    Called right after wake word detection.
    Uses full vocabulary (no grammar restriction) so Laysan
    understands any sentence the user says.

    Stops when:
      - Vosk returns a final result, OR
      - silence_limit seconds of silence after speech, OR
      - timeout seconds total

    Shows live partial transcript with confidence indicator.
    Tries primary language first, falls back to Russian if nothing heard.
    """

    def _run_recognition(lang: str) -> str | None:
        rec = _make_recognizer(lang, use_grammar=False)
        if not rec:
            return None

        print(f"  [LISTEN] Listening [{lang.upper()}]...")
        _clear_queue()

        start_time       = time.time()
        last_speech_time = time.time()
        best_partial     = ""
        heard_something  = False

        with _open_mic():
            while True:
                elapsed = time.time() - start_time

                # Hard timeout
                if elapsed > timeout:
                    print(f"\n  [TIMEOUT] Timeout after {timeout}s.")
                    break

                # Silence timeout — only after something was heard
                if heard_something:
                    silence = time.time() - last_speech_time
                    if silence > silence_limit:
                        print(f"\n  [PROCESSING] Processing...")
                        break

                try:
                    data = _audio_queue.get(timeout=0.3)

                    if rec.AcceptWaveform(data):
                        # Final result
                        result = json.loads(rec.Result())
                        text   = result.get("text", "").strip()
                        if text:
                            print(f"\n  [CMD] Command [{lang.upper()}]: '{text}'")
                            return text

                    else:
                        # Partial result
                        partial = json.loads(
                            rec.PartialResult()
                        ).get("partial", "").strip()

                        if partial:
                            heard_something  = True
                            last_speech_time = time.time()
                            best_partial     = partial

                            # Progress bar — fills as speech continues
                            bar_len  = min(20, int(elapsed / timeout * 20))
                            bar      = "█" * bar_len + "░" * (20 - bar_len)
                            print(
                                f"  [MIC] [{bar}] '{partial}'          ",
                                end="\r"
                            )

                except queue.Empty:
                    continue

                except Exception as e:
                    print(f"\n  ❌  Command error: {e}")
                    break

        # Force final result from whatever was heard
        if heard_something:
            try:
                final = json.loads(rec.FinalResult()).get("text", "").strip()
                result = final or best_partial
                if result:
                    print(f"\n  [CMD] Command [{lang.upper()}]: '{result}'")
                    return result
            except Exception:
                if best_partial:
                    return best_partial

        return None

    # Try primary language first
    result = _run_recognition(PRIMARY_LANG)
    if result:
        return result

    # If nothing heard — try fallback language
    for lang in FALLBACK_LANGS:
        print(f"  🔄  Trying {lang.upper()} recognition...")
        result = _run_recognition(lang)
        if result:
            return result

    print("\n  ❓  Nothing heard.")
    return None


# ── Utilities ──────────────────────────────────────────────────────────────────

def list_microphones():
    """Print all input devices with their index numbers."""
    print("\n  Available microphones:")
    devices = sd.query_devices()
    for i, dev in enumerate(devices):
        if dev["max_input_channels"] > 0:
            default = " ← default" if i == sd.default.device[0] else ""
            print(f"    [{i}] {dev['name']}{default}")
    print()


def set_wake_word(word: str):
    """Change wake word at runtime."""
    global WAKE_WORD
    WAKE_WORD = word.lower()
    print(f"  🔑  Wake word set to: '{WAKE_WORD}'")


def set_mic(index: int):
    """Change microphone at runtime."""
    global MIC_INDEX
    MIC_INDEX = index
    print(f"  🎙️  Microphone set to index: {index}")


# ── Dev test ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n" + "═" * 52)
    print("  LISTENER TEST — Vosk offline")
    print("═" * 52)

    list_microphones()
    load_all_models()

    print("─" * 52)
    print(f"  Say '{WAKE_WORD}' to test wake word...\n")

    while True:
        detected = listen_for_wake_word()

        if detected:
            print("\n  ✅  Wake word detected!\n")
            print("  Now say a full command...\n")

            cmd = listen_for_command()

            if cmd:
                print(f"\n  ✅  Got command: '{cmd}'")
            else:
                print("\n  ❌  No command detected.")

            print("\n" + "─" * 52)
            print(f"  Listening again... say '{WAKE_WORD}'\n")