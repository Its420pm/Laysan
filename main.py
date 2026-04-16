import time
import threading
import queue
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

from core.listener import (
    load_all_models,
    listen_for_wake_word,
    listen_for_command
)

from core.brain import process_command, truncate_to_words, truncate_chunk
from core.router import execute_action
from tts.speaker_kkr import KKR_Speaker


speaker = KKR_Speaker()
speech_queue = queue.Queue()  # Queue for async speech
speech_thread = None


def speak_async(text):
    """Queue text for async speech (non-blocking)"""
    speech_queue.put(text)


def speech_worker():
    """Background thread that processes speech queue"""
    while True:
        try:
            text = speech_queue.get(timeout=0.01)
            if text is None:  # Poison pill to stop
                break
            # Send to speaker - generation + playback happens in parallel
            speaker.speak(text)
        except queue.Empty:
            continue
        except Exception as e:
            print(f"[TTS ERROR] {e}")


def speak(text):
    """Blocking speech (for immediate responses)"""
    speaker.speak(text)


def stop_speaking():
    speaker.stop()


# ─────────────────────────────
# REALTIME STREAMING HANDLER
# ─────────────────────────────

def send_phrase(text):
    """Send phrase to TTS and print - NO delays between phrases"""
    if text.strip():
        print(f"[LAYSAN] {text.strip()}")
        speak_async(text.strip())


def handle_stream(chunk_generator):
    """
    Fast streaming: Send first 5-6 words ONLY, then stop.
    For speed, we truncate to max 6 words total.
    """
    buffer = ""
    total_words = 0
    max_response_words = 6
    sent_phrase = False
    
    try:
        for chunk in chunk_generator:
            buffer += chunk
            
            # Count total words accumulated
            total_words = len(buffer.split())
            
            # If we've got a sentence or reached word limit, send it
            if "." in buffer or "!" in buffer or "?" in buffer or total_words >= max_response_words:
                # Send up to first sentence or word limit
                for punct in [".", "!", "?"]:
                    if punct in buffer:
                        idx = buffer.index(punct)
                        text = buffer[:idx + 1]
                        buffer = buffer[idx + 1:].lstrip()
                        break
                else:
                    # No punctuation, send word-truncated version
                    words = buffer.split()
                    if len(words) > max_response_words:
                        text = " ".join(words[:max_response_words]) + "."
                        buffer = ""
                    else:
                        text = buffer
                        buffer = ""
                
                if text.strip():
                    send_phrase(text.strip())
                    sent_phrase = True
                
                # Stop after first complete phrase
                if sent_phrase:
                    break
        
        # Send any remaining text (shouldn't be much)
        if buffer.strip() and not sent_phrase:
            send_phrase(buffer.strip())
                
    except Exception as e:
        print(f"[STREAM ERROR] {e}")
        speak_async("Sorry, error.")


# ─────────────────────────────
# COMMAND HANDLER
# ─────────────────────────────

def handle_command(text):
    print("[YOU]", text)

    if "stop" in text.lower():
        stop_speaking()
        return

    try:
        result = process_command(text)

        # [COMMAND] COMMAND WITH QUICK REPLY (1-2 words) + ACTION
        if result["type"] == "command_action":
            quick_reply = result["reply"]
            action = result.get("action")
            
            print(f"[LAYSAN] {quick_reply}")
            speak(quick_reply)  # Quick immediate response
            
            # Execute action in background (don't block speech)
            if action:
                def execute_bg():
                    try:
                        result = execute_action(action)
                        print(f"[ACTION RESULT] {result}")
                    except Exception as e:
                        print(f"[ACTION ERROR] {e}")
                
                action_thread = threading.Thread(target=execute_bg, daemon=True)
                action_thread.start()
            
            return

        # [STREAMING] STREAMING RESPONSE (chunks come as generator)
        if result["type"] == "stream_speech":
            handle_stream(result["chunks"])
            return

        # [SPEECH] NORMAL SPEECH RESPONSE (full text at once)
        if result["type"] == "speech":
            text = result['data']
            # Truncate to 6 words max
            text = truncate_to_words(text, max_words=6)
            print(f"[LAYSAN] {text}")
            speak(text)
            return

        # [ACTION] ACTION RESPONSE (command executed)
        if result["type"] == "action":
            action_result = result["data"]
            reply = action_result.get("message", str(action_result))
            if reply:
                print(f"[LAYSAN] {reply}")
                speak(reply)
            return

    except Exception as e:
        print(f"[ERROR] {e}")
        speak("Sorry, something went wrong.")


# ─────────────────────────────
# WAKE LOOP
# ─────────────────────────────

def wake_loop():
    while True:
        wake = listen_for_wake_word()

        if wake:
            print("Wake detected")

            speak("Yes?")
            # Reduced from 0.2 to 0.08 - still safe but faster!
            time.sleep(0.08)

            cmd = listen_for_command()

            if cmd:
                handle_command(cmd)


# ─────────────────────────────
# MAIN
# ─────────────────────────────

if __name__ == "__main__":
    print(" Laysan starting...")
    
    # Start background speech worker
    speech_thread = threading.Thread(target=speech_worker, daemon=True)
    speech_thread.start()
    
    try:
        print("Load models...")
        load_all_models()
        print(" Ready! Waiting for wake word...\n")
        
        wake_loop()
        
    except KeyboardInterrupt:
        print("\n  Shutting down...")
    except Exception as e:
        print(f" Error: {e}")
    finally:
        speech_queue.put(None)  # Stop worker
        speaker.stop()         # Stop TTS
        print("Goodbye!")

def main():
    print("Laysan starting...")

    load_all_models()

    speak("Ready")

    t = threading.Thread(target=wake_loop, daemon=True)
    t.start()

    while True:
        time.sleep(1)