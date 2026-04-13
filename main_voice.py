from core.listener import listen_stream
from core.brain import process_command
from core.router import execute_action
from core.speaker import speak

print("🎤 Laysan Voice Assistant started...\n")

for text in listen_stream():

    if not text:
        continue

    print("👂 You said:", text)

    if text.lower() in ["exit", "stop", "выход"]:
        print("👋 Shutting down...")
        break

    result = process_command(text)

    # ⚙️ если действие
    if result["type"] == "structured":
        execute_action(result["data"])

    # 🔊 если ответ
    else:
        speak(result["data"])