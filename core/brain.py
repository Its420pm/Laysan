import json
import requests
from core.router import execute_action
from memory.user_profile import (
    add_fact,
    get_facts
)

# ─────────────────────────────────────────────
# 🧠 SHORT MEMORY (conversation context)
# ─────────────────────────────────────────────

short_memory = []
MAX_SHORT = 6


def add_to_memory(role: str, content: str):
    short_memory.append({"role": role, "content": content})
    if len(short_memory) > MAX_SHORT:
        short_memory.pop(0)


def get_short_memory():
    return "\n".join(
        f"{m['role']}: {m['content']}" for m in short_memory[-5:]
    )


# ─────────────────────────────────────────────
# ⚡ FAST INTENT ROUTER
# ─────────────────────────────────────────────

def detect_intent(text: str) -> str:
    t = text.lower()

    if any(w in t for w in ["открой", "open", "запусти"]):
        return "desktop"

    if any(w in t for w in ["музыку", "music", "play", "включи"]):
        return "music"

    if any(w in t for w in ["погода", "weather"]):
        return "weather"

    if any(w in t for w in ["скрин", "screenshot"]):
        return "desktop"

    return "chat"


def build_fast_action(intent: str, text: str):
    t = text.lower()

    if intent == "desktop":
        apps = ["chrome", "telegram", "spotify", "steam", "notepad"]
        for app in apps:
            if app in t:
                return {"type": "desktop", "action": "open", "app": app}

        if "screenshot" in t or "скрин" in t:
            return {"type": "desktop", "action": "screenshot"}

    if intent == "music":
        return {"type": "music", "action": "play", "query": text}

    if intent == "weather":
        return {"type": "location", "action": "weather"}

    return None


# ─────────────────────────────────────────────
# 🧠 SYSTEM PROMPTS
# ─────────────────────────────────────────────

SYSTEM_ACTION = """
You are a function-calling engine.

Return ONLY valid JSON.
No explanation. No markdown.

Allowed format:
{
  "type": "desktop|music|location|web_search|game_mode|alarm",
  "action": "...",
  "app": "...",
  "query": "...",
  "city": "..."
}

IMPORTANT:
If user shares personal info, also output:
{"memory": "...fact about user"}

Return ONLY JSON.
"""

SYSTEM_CHAT = """
You are Laysan, a smart personal assistant.
Be short (1–2 sentences max).
Reply in user's language.

You know user facts:
{facts}
"""


# ─────────────────────────────────────────────
# 🧠 OLLAMA CALL
# ─────────────────────────────────────────────

def call_llm(prompt: str, system: str):
    full_prompt = f"""
{system}

User memory (facts):
{get_facts()}

Chat memory:
{get_short_memory()}

User:
{prompt}
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": full_prompt,
            "stream": False
        }
    )

    return response.json()["response"].strip()


# ─────────────────────────────────────────────
# 🧩 JSON PARSER
# ─────────────────────────────────────────────

def parse_json(text: str):
    try:
        return json.loads(text)
    except:
        return None


# ─────────────────────────────────────────────
# 🎯 MAIN PIPELINE
# ─────────────────────────────────────────────

def process_command(user_text: str):
    add_to_memory("user", user_text)

    intent = detect_intent(user_text)

    # 1. FAST PATH
    fast_action = build_fast_action(intent, user_text)
    if fast_action:
        execute_action(fast_action)
        return {"type": "structured", "data": fast_action}

    # 2. LLM ACTION
    if intent != "chat":
        raw = call_llm(user_text, SYSTEM_ACTION)
        parsed = parse_json(raw)

        if parsed:
            execute_action(parsed)
            return {"type": "structured", "data": parsed}

    # 3. CHAT
    reply = call_llm(user_text, SYSTEM_CHAT)
    add_to_memory("assistant", reply)

    return {"type": "speech", "data": reply}

# ─────────────────────────────────────────────
# 🧪 TEST LOOP
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("🧠 Laysan Brain v3 (Memory + Ollama)")
    print("Type 'exit' to quit\n")

    while True:
        try:
            user_input = input("You: ").strip()

            if user_input.lower() == "exit":
                break

            result = process_command(user_input)

            if result["type"] == "structured":
                print("ACTION:", json.dumps(result["data"], indent=2, ensure_ascii=False))
            else:
                print("SAY:", result["data"])

        except KeyboardInterrupt:
            break