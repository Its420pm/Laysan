"""
Performance optimizations for Laysan - fast responses under 1 second.
"""

import time

# ─────────────────────────────────────────────
# RESPONSE TIME TARGETS
# ─────────────────────────────────────────────

RESPONSE_TARGETS = {
    "wake_to_listen": 0.08,        # ms between wake and listening
    "listen_to_response": 0.5,     # ms max for response generation
    "response_to_speech": 0.1,     # ms for preparing speech
    "max_answer_words": 6,         # maximum words in response
}

# ─────────────────────────────────────────────
# WORD COUNT UTILITIES
# ─────────────────────────────────────────────

def count_words(text: str) -> int:
    """Count words in text"""
    return len(text.split()) if text else 0


def is_too_long(text: str, max_words: int = 6) -> bool:
    """Check if text exceeds word limit"""
    return count_words(text) > max_words


def truncate_words(text: str, max_words: int = 6) -> str:
    """Truncate text to max words"""
    words = text.split()
    if len(words) <= max_words:
        return text.strip()
    
    result = " ".join(words[:max_words])
    
    # Clean trailing punctuation
    if result.endswith(","):
        result = result[:-1]
    
    # Add period if no punctuation
    if result and result[-1] not in ".!?,":
        result += "."
    
    return result


# ─────────────────────────────────────────────
# RESPONSE TIMING MONITOR
# ─────────────────────────────────────────────

class ResponseTimer:
    def __init__(self):
        self.start_time = None
        self.times = {}
    
    def start(self):
        self.start_time = time.time()
    
    def mark(self, stage: str):
        """Mark stage completion"""
        if self.start_time:
            elapsed = (time.time() - self.start_time) * 1000  # ms
            self.times[stage] = elapsed
            if elapsed > 1000:  # Over 1 second
                print(f"   ⚠️ {stage}: {elapsed:.0f}ms (slow!)")
    
    def get_total(self) -> float:
        """Get total response time in ms"""
        if self.start_time:
            return (time.time() - self.start_time) * 1000
        return 0
    
    def report(self):
        """Print timing report"""
        total = self.get_total()
        print(f"   ⏱️ Total: {total:.0f}ms")
        for stage, ms in self.times.items():
            print(f"      {stage}: {ms:.0f}ms")


# ─────────────────────────────────────────────
# QUICK CANNED RESPONSES
# ─────────────────────────────────────────────

QUICK_RESPONSES = {
    "opening": ["Открываю", "Запускаю", "Включаю"],
    "playing": ["Включаю музыку", "Поехали", "Сейчас"],
    "checking": ["Проверяю", "Один момент", "Смотрю"],
    "ok": ["Окей", "Готово", "Ладно"],
    "yes": ["Да", "Конечно", "Слушаю"],
    "error": ["Ошибка", "Не получилось", "Sorry"],
}


def get_random_response(category: str) -> str:
    """Get random quick response"""
    import random
    if category in QUICK_RESPONSES:
        return random.choice(QUICK_RESPONSES[category])
    return "Окей"


if __name__ == "__main__":
    # Test truncation
    test_text = "Это очень длинный ответ который содержит много информации и слов"
    print(f"Original ({count_words(test_text)} words): {test_text}")
    print(f"Truncated ({count_words(truncate_words(test_text))} words): {truncate_words(test_text)}")
