import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel
import queue
import threading
import time

# ─────────────────────────────
# ⚙️ CONFIG
# ─────────────────────────────

SAMPLE_RATE = 16000
CHUNK_DURATION = 0.5   # каждые 0.5 сек читаем
BUFFER_DURATION = 2.0  # окно анализа (сек)

# ─────────────────────────────
# 🧠 MODEL
# ─────────────────────────────

model = WhisperModel("base", compute_type="int8")

# ─────────────────────────────
# 🎤 AUDIO QUEUE
# ─────────────────────────────

audio_queue = queue.Queue()
audio_buffer = []


def callback(indata, frames, time_info, status):
    audio_queue.put(indata.copy())


# ─────────────────────────────
# 🧠 STREAM PROCESSOR
# ─────────────────────────────

def process_audio():
    global audio_buffer

    last_text = ""

    while True:
        chunk = audio_queue.get()
        audio_buffer.append(chunk)

        # ограничиваем буфер (~2 сек)
        total_len = sum(len(c) for c in audio_buffer)
        max_len = int(SAMPLE_RATE * BUFFER_DURATION)

        while total_len > max_len:
            removed = audio_buffer.pop(0)
            total_len -= len(removed)

        # объединяем
        audio_np = np.concatenate(audio_buffer, axis=0).flatten()

        # Whisper expects float32
        segments, _ = model.transcribe(audio_np, language="auto")

        text = " ".join([s.text for s in segments]).strip()

        # убираем повторы
        if text and text != last_text:
            last_text = text
            yield text


# ─────────────────────────────
# 🚀 MAIN STREAM FUNCTION
# ─────────────────────────────

def listen_stream():
    print("🎤 Ultra-fast listening...")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        blocksize=int(SAMPLE_RATE * CHUNK_DURATION),
        callback=callback
    ):
        for text in process_audio():
            yield text