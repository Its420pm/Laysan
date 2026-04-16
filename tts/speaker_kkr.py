import threading
import queue
import sounddevice as sd
import numpy as np
import os
import time
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

from kokoro import KPipeline


class KKR_Speaker:
    def __init__(self):
        self.pipeline = KPipeline(lang_code="a")
        self.voice = "af_bella"

        self.text_queue = queue.Queue()      # Input text to generate
        self.audio_queue = queue.Queue()     # Generated audio ready to play
        self.stop_flag = threading.Event()

        # Start generator thread (converts text → audio)
        threading.Thread(target=self._generator_worker, daemon=True).start()
        
        # Start playback thread (plays audio)
        threading.Thread(target=self._playback_worker, daemon=True).start()

    def speak(self, text: str):
        """Queue text for generation and playback"""
        if not text:
            return
        self.text_queue.put(text)

    def stop(self):
        self.stop_flag.set()
        with self.text_queue.mutex:
            self.text_queue.queue.clear()
        with self.audio_queue.mutex:
            self.audio_queue.queue.clear()
        sd.stop()

    def _generator_worker(self):
        """Generate audio from text in parallel with playback"""
        while True:
            text = self.text_queue.get()
            
            # Handle poison pill
            if text is None:
                self.audio_queue.put(None)
                self.text_queue.task_done()
                break
            
            self.stop_flag.clear()

            try:
                audio_chunks = []
                
                # Generate audio chunks from text
                for _, _, audio in self.pipeline(text, voice=self.voice, speed=1):
                    if self.stop_flag.is_set():
                        break
                    audio_chunks.append(audio)
                
                # Concatenate all audio chunks
                if audio_chunks:
                    full_audio = np.concatenate(audio_chunks, axis=0)
                    # Queue the ready audio for playback
                    self.audio_queue.put((text, full_audio))
                else:
                    print(f"[TTS] No audio generated for: {text[:50]}...")

            except Exception as e:
                print(f"[TTS GEN ERROR] {e}")
            finally:
                self.text_queue.task_done()

    def _playback_worker(self):
        """Play pre-generated audio while next is being generated"""
        while True:
            try:
                item = self.audio_queue.get(timeout=0.1)
            except queue.Empty:
                continue
            
            # Handle poison pill
            if item is None:
                self.audio_queue.task_done()
                break
            
            text, full_audio = item
            
            try:
                # Stop any current playback
                sd.stop()
                
                # Play audio (blocking - will wait until done)
                sd.play(full_audio, 24000)
                sd.wait()  # Wait for playback to finish

            except Exception as e:
                print(f"[PLAYBACK ERROR] {e}")
            finally:
                self.audio_queue.task_done()