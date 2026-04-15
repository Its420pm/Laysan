import sys
import time

from click import command
from core.listener import load_all_models, listen_for_wake_word, listen_for_command
from core.speaker  import speak, speak_async
from core.brain    import process_command
from skills.screen_control import execute_task
from skills.game_mode      import activate_game_mode
from skills.music          import handle_music
from skills.desktop        import handle_desktop
from skills.web_search     import handle_search
from skills.location       import handle_location
from skills.alarm import set_alarm
import re
from skills.alarm import load_alarms
load_alarms()

# ── Status display ─────────────────────────────────────────────────────────────

STATES = {
    "sleeping": ("⬜", "Sleeping      — say 'Jarvis' or 'Laysan'"),
    "hearing":  ("🟡", "Hearing...    — speak your command"),
    "thinking": ("🟣", "Thinking...   — processing"),
    "acting":   ("🔵", "Acting...     — doing the task"),
    "speaking": ("🟢", "Speaking...   — playing response"),
    "error":    ("🔴", "Error         — something went wrong"),
}

def set_status(state: str):
    icon, label = STATES.get(state, ("⬜", state))
    sys.stdout.write(f"\r  {icon}  Laysan: {label}    ")
    sys.stdout.flush()

def log(who: str, text: str):
    icon = "🧑" if who == "you" else "🤖"
    sys.stdout.write(f"\n  {icon}  {who.upper()}: {text}\n")
    sys.stdout.flush()


# ── Command router ─────────────────────────────────────────────────────────────

def route(d: dict) -> str:
    """
    Takes a parsed JSON dict from brain.py and routes it
    to the correct skill. Returns a spoken reply string.
    """
    task_type = d.get("type", "").lower()

    # ── Screen control (WhatsApp, Telegram, any app) ──
    if task_type == "screen_control":
        speak_async("On it.")
        return execute_task(d)

    # ── Game mode ─────────────────────────────────────
    elif task_type == "game_mode":
        speak_async("Game time, setting everything up.")
        return activate_game_mode(d.get("command", ""))

    # ── Music ─────────────────────────────────────────
    elif task_type == "music":
        action = d.get("action", "")
        if action == "play":
            speak_async("Playing now.")
        return handle_music(d)

    # ── Desktop (open apps, volume, screenshot) ───────
    elif task_type == "desktop":
        return handle_desktop(d)

    # ── Web search ────────────────────────────────────
    elif task_type == "web_search":
        speak_async("Let me look that up.")
        return handle_search(d.get("query", ""))

    # ── Location & weather ────────────────────────────
    elif task_type == "location":
        return handle_location(d)

    # ── Unknown ───────────────────────────────────────
    else:
        return f"I understood the command but don't know how to do '{task_type}' yet."


# ── Main command handler ───────────────────────────────────────────────────────

def handle_command(user_text: str):
    log("you", user_text)

    # ── Built-in commands (no AI needed) ──────────────
    text_lower = user_text.lower().strip()

    if any(w in text_lower for w in ["stop", "shut up", "quiet", "silence"]):
        speak("Okay, I'll be quiet.")
        return

    if any(w in text_lower for w in ["goodbye", "bye", "see you", "пока", "до свидания"]):
        speak("Goodbye! Call me when you need me.")
        return

    if "your name" in text_lower or "who are you" in text_lower:
        speak("I'm Laysan, your personal assistant.")
        return

    if any(w in text_lower for w in ["how are you", "how are u", "как дела"]):
        speak("I'm doing great, thank you for asking! What can I do for you?")
        return

    # ── Send to AI brain ──────────────────────────────
    set_status("thinking")
    result = process_command(user_text)

    # ── Plain speech reply ────────────────────────────
    if result["type"] == "speech":
        reply = result["data"]
        log("laysan", reply)
        set_status("speaking")
        speak(reply)
        return

    # ── Structured action ─────────────────────────────
    d = result["data"]
    set_status("acting")

    try:
        reply = route(d)
    except Exception as e:
        print(f"\n  ❌  Skill error: {e}")
        reply = "I ran into a problem doing that. Please try again."
        set_status("error")

    log("laysan", reply)
    set_status("speaking")
    speak(reply)

    if "set alarm" in command:
        match = re.search(r'\b(\d{1,2}:\d{2}(?:\s*(?:am|pm))?|\d{1,2}\s*(?:am|pm))\b', command, re.IGNORECASE)

        if match:
            set_alarm(match.group(1))
            print("Alarm set")
        else:
            print("Say time like 07:30 or 7:30 am")

    # остальные команды
# ── Main loop ──────────────────────────────────────────────────────────────────

def main():
    print("\n" + "═" * 55)
    print("  LAYSAN — personal AI assistant")
    print("  Say 'Jarvis' or 'Laysan' to wake her up")
    print("═" * 55 + "\n")

    # Load Vosk models before anything else
    load_all_models()

    speak("Hi, I'm Laysan. Say my name when you need me.")
    set_status("sleeping")

    while True:

        # ── Phase 1: wait for wake word ────────────────
        try:
            wake_detected = listen_for_wake_word()
        except Exception as e:
            print(f"\n  ⚠️  Listener crashed: {e} — restarting in 2s...")
            time.sleep(2)
            continue

        if not wake_detected:
            continue

        # ── Phase 2: listen for command ────────────────
        set_status("hearing")
        speak_async("Yes?")
        time.sleep(0.6)   # wait for "Yes?" to finish before listening

        command = listen_for_command()

        if not command:
            speak("I didn't catch that. Try again.")
            set_status("sleeping")
            continue

        # ── Phase 3: handle the command ────────────────
        handle_command(command)

        # ── Back to sleep ──────────────────────────────
        set_status("sleeping")
        print()   # newline so next status line is clean


if __name__ == "__main__":
    main()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  👋  Laysan stopped. Goodbye!\n")