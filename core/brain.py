# -*- coding: utf-8 -*-
import json
import requests
import os
from dotenv import load_dotenv
import time
import random

# Load environment variables from .env
load_dotenv()

from core.router import execute_action
from memory.user_profile import (
    add_fact,
    get_facts
) 
# ─────────────────────────────────────────────
# [MEMORY] SHORT MEMORY (conversation context)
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
# [TRANSLATE] RUSSIAN TO ENGLISH
# ─────────────────────────────────────────────

def translate_russian_to_english(text: str) -> str:
    """Try to detect Russian and translate to English via LLM or simple fallback"""
    # Check if text contains Cyrillic characters
    has_cyrillic = any(ord(c) > 127 and ord(c) < 1000 for c in text)
    
    if not has_cyrillic:
        return text  # Not Russian, return as-is
    
    try:
        # Use LLM to translate Russian to English
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": f"Translate to English ONLY. No explanation. Just the translation. Russian: {text}",
                "stream": False
            },
            timeout=5
        )
        translated = response.json()["response"].strip()
        # Clean up common LLM outputs
        translated = translated.replace("English: ", "").replace("Translation: ", "").strip()
        return translated
    except:
        return text  # If translation fails, use original


# ─────────────────────────────────────────────
# [OPTIMIZE] TRUNCATE RESPONSES
# ─────────────────────────────────────────────

def truncate_to_words(text: str, max_words: int = 6) -> str:
    """Trim response to maximum word count"""
    words = text.strip().split()
    if len(words) <= max_words:
        return text.strip()
    
    truncated = " ".join(words[:max_words])
    # Remove incomplete sentence at end if needed
    if truncated.endswith(","):
        truncated = truncated[:-1]
    
    return truncated.rstrip(".,;:!?") + "."


def truncate_chunk(chunk: str, max_words: int = 6) -> str:
    """Trim a streaming chunk to word limit"""
    words = chunk.split()
    if len(words) <= max_words:
        return chunk
    return " ".join(words[:max_words])


# ─────────────────────────────────────────────
# [FAST] FAST INTENT ROUTER
# ─────────────────────────────────────────────

def detect_intent(text: str) -> str:
    t = text.lower()

    if any(w in t for w in ["open", "launch", "start", "открой", "запусти", "включи"]):
        return "desktop"

    if any(w in t for w in ["music", "play", "song", "музыку", "музыка", "поставь", "включи"]):
        return "music"

    if any(w in t for w in ["weather", "погода", "температура"]):
        return "weather"

    if any(w in t for w in ["screenshot", "скрин", "скриншот"]):
        return "desktop"
    
    if any(w in t for w in ["game", "play", "minecraft", "valorant", "steam", "cs", "gta", "fortnite", "cyberpunk", "witcher", "игр", "игру"]):
        return "game"

    return "chat"


def build_fast_action(intent: str, text: str):
    t = text.lower()

    if intent == "desktop":
        apps = ["chrome", "telegram", "spotify", "steam", "notepad"]
        for app in apps:
            if app in t:
                return {"type": "desktop", "action": "open", "app": app}

        if "screenshot" in t:
            return {"type": "desktop", "action": "screenshot"}

    if intent == "music":
        # Always play music - use query if specific, otherwise use default
        action_words = ["turn on", "play", "start playing", "the music", "music",
                       "включи", "музыку", "музыка", "поставь", "включи музыку"]
        query = text.lower()
        
        for action in action_words:
            query = query.replace(action, "").strip()
        
        # If no specific query after removing action words, use default
        if not query or len(query) < 2:
            query = "lofi"  # Default to lofi music
        
        return {"type": "music", "action": "play", "query": query}

    if intent == "weather":
        return {"type": "location", "action": "weather"}
    
    if intent == "game":
        # Extract game name from text
        game_keywords = ["minecraft", "valorant", "cs", "csgo", "gta", "fortnite", "cyberpunk", "witcher", "steam"]
        game_name = ""
        for keyword in game_keywords:
            if keyword in t:
                game_name = keyword
                break
        
        if not game_name:
            game_name = text.strip()
        
        return {"type": "game_mode", "command": game_name}

    return None


# ─────────────────────────────────────────────
# [PROMPTS] SYSTEM PROMPTS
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
IMPORTANT: Be VERY SHORT. Maximum 5-6 words per response. No long sentences.

*** CRITICAL: ALWAYS respond in English ONLY. Never respond in any other language. ***
Even if the user writes in Russian, Chinese, Spanish, or any other language - ALWAYS respond in English.

Be helpful but concise.

User facts:
{facts}
"""


# ─────────────────────────────────────────────
# [OLLAMA] OLLAMA CALL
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

def stream_llm(prompt: str, system: str):
    """Stream response from LLM with minimal latency - truncated to 6 words"""
    import requests
    import json

    full_prompt = f"""{system}

User memory:
{get_facts()}

Chat memory:
{get_short_memory()}

User: {prompt}"""

    response = None
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": full_prompt,
                "stream": True
            },
            stream=True,
            timeout=60
        )
        
        word_count = 0
        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line)
                    chunk = data.get("response", "")
                    if chunk:
                        # Count words and stop at ~6 words
                        word_count += len(chunk.split())
                        if word_count > 6:
                            # Stop streaming - connection will close in finally
                            break
                        yield chunk
                except:
                    pass
    except Exception as e:
        print(f"[LLM ERROR] {e}")
        yield "Sorry"
    finally:
        # Ensure connection is properly closed
        if response:
            try:
                response.close()
            except:
                pass 

# ─────────────────────────────────────────────
# 🧩 JSON PARSER
# ─────────────────────────────────────────────

def parse_json(text: str):
    try:
        return json.loads(text)
    except:
        return None


# ─────────────────────────────────────────────
# [CLASSIFIER] COMMAND CLASSIFIER (FAST)
# ─────────────────────────────────────────────

COMMAND_KEYWORDS = {
    "desktop": ["открой", "open", "запусти", "launch", "включи"],
    "music": ["музыку", "music", "play", "включи", "поставь", "трек", "песню"],
    "weather": ["погода", "weather", "температура", "temperature"],
    "alarm": ["алярм", "alarm", "будильник", "напомни", "remind"],
    "game": ["игру", "game", "play game", "запусти игру", "minecraft", "valorant", "steam", "cs", "gta", "fortnite", "cyberpunk", "witcher"],
    "screenshot": ["скрин", "screenshot", "снимок", "фото"],
}

def is_command(text: str) -> bool:
    """ULTRA FAST: Check if text is a command (not a question)"""
    t = text.lower()
    
    # [CHECK] If starts with ?, it's a question
    if t.startswith("?"):
        return False
    
    # [CHECK] Question keywords at start (RU + EN)
    question_starts = (
        "что", "почему", "как", "где", "кто", "когда", "зачем", "сколько",
        "why", "how", "where", "who", "when", "what's", "what is",
        "can you", "could you", "tell me", "explain", "would you"
    )
    if t.startswith(question_starts):
        return False
    
    # [CHECK] Use COMMAND_KEYWORDS dictionary (covers both RU + EN)
    for category, keywords in COMMAND_KEYWORDS.items():
        if any(kw in t for kw in keywords):
            return True
    
    # [DEFAULT] If not detected as command, treat as question
    return False


# ─────────────────────────────────────────────
# [RESPONSES] QUICK RESPONSES FOR COMMANDS
# ─────────────────────────────────────────────

QUICK_REPLIES = {
    "desktop": {
        "en": ["Opening it now", "Got it", "Sure thing"],
    },
    "music": {
        "en": ["Playing it", "Starting now", "Here we go"]
    },
    "weather": {
        "en": ["Getting weather", "One sec", "Let me check"]
    },
    "alarm": {
        "en": ["Setting it", "Got it", "Done"]
    },
    "screenshot": {
        "en": ["Taking screenshot", "Got it", "Sure"]
    },
    "game": {
        "en": ["Starting game", "Let's play", "Here we go"]
    }
}

def get_quick_reply(intent: str, text: str) -> str:
    """Get a quick 1-2 word response for command"""
    import random
    lang = "ru" if any(ord(c) > 127 for c in text if c.isalpha()) else "en"
    
    if intent in QUICK_REPLIES:
        return random.choice(QUICK_REPLIES[intent][lang])
    return "Got it" if lang == "en" else "Окей"


# ─────────────────────────────────────────────
# [PIPELINE] MAIN PIPELINE
# ─────────────────────────────────────────────


def process_command(text: str):
    """
    Fast command processing:
    - Detect if command or question (<100ms)
    - For commands: quick reply + execute action
    - For questions: return stream generator
    """
    original_text = text
    # Translate Russian to English for processing
    text = translate_russian_to_english(text)
    text_lower = text.lower()
    
    add_to_memory("user", original_text)

    # [CHECK] CHECK IF THIS IS A COMMAND (fast path)
    is_cmd = is_command(text_lower)
    
    if is_cmd:
        # [EXECUTE] FAST ACTION EXECUTION
        intent = detect_intent(text_lower)
        fast_action = build_fast_action(intent, text_lower)
        
        if fast_action:
            try:
                # [REPLY] QUICK REPLY (1-2 words) before action
                quick_reply = get_quick_reply(intent, original_text)
                action_result = execute_action(fast_action)
                add_to_memory("assistant", quick_reply)
                
                return {
                    "type": "command_action",
                    "reply": quick_reply,
                    "action": action_result
                }
            except Exception as e:
                print(f"[ACTION ERROR] {e}")
                return {
                    "type": "speech",
                    "data": f"Sorry, I couldn't execute that: {str(e)}"
                }
    
    # [CHAT] NOT A COMMAND = STREAMING CHAT RESPONSE
    def chat_generator():
        try:
            for chunk in stream_llm(original_text, SYSTEM_CHAT):
                yield chunk
        except Exception as e:
            print(f"[STREAM ERROR] {e}")
            yield "Sorry, I'm having trouble right now."
    
    return {
        "type": "stream_speech",
        "chunks": chat_generator()
    }
# ─────────────────────────────────────────────
# 🧪 TEST LOOP
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("[BRAIN] Laysan Brain v3 (Memory + Ollama)")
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