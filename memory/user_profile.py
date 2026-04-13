import json
import os

MEMORY_FILE = "memory.json"

memory = {
    "facts": [],
    "preferences": {}
}


# ─────────────────────────────
# LOAD / SAVE
# ─────────────────────────────

def load_memory():
    global memory
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            memory = json.load(f)


def save_memory():
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)


# ─────────────────────────────
# FACTS
# ─────────────────────────────

def add_fact(fact: str):
    if fact not in memory["facts"]:
        memory["facts"].append(fact)
        save_memory()


def get_facts():
    return memory["facts"]


# ─────────────────────────────
# PREFERENCES
# ─────────────────────────────

def set_preference(key: str, value):
    memory["preferences"][key] = value
    save_memory()


def get_preferences():
    return memory["preferences"]