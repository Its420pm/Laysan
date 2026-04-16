#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Russian language support in Laysan
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from core.listener import _sounds_like_wake_word, WAKE_TRIGGERS, PRIMARY_LANG

print("\nТест русского языка в Laysan\n")

print(f"Основной язык: {PRIMARY_LANG.upper()}")
print(f"Слово пробуждения: 'laysan' или 'ляйсан'\n")

# Test cases
test_cases = [
    # Russian variants - should match
    ("ляйсан", True, "Основной русский вариант"),
    ("лейсан", True, "Альтернативный русский"),
    ("лаисан", True, "Еще один вариант"),
    ("ласан", True, "Сокращенный"),
    
    # English variants - should match
    ("laysan", True, "English variant"),
    ("laisan", True, "English alt"),
    
    # False positives - should NOT match
    ("привет", False, "Greeting (should NOT match)"),
    ("hello", False, "English greeting (should NOT match)"),
    ("лиисан", False, "Wrong pronunciation"),
    ("закуски", False, "Random word"),
]

print("Результаты тестирования:\n")

passed = 0
failed = 0

for text, expected, description in test_cases:
    result = _sounds_like_wake_word(text)
    status = "OK" if result == expected else "FAIL"
    
    if result == expected:
        passed += 1
    else:
        failed += 1
    
    print(f"[{status}] '{text}' -> {result} (ожидается {expected})")

print("\n" + "="*50)
print(f"Результаты: {passed} прошло / {failed} ошибок")
print("="*50 + "\n")

if failed == 0:
    print("Все тесты пройдены. Русский язык работает.\n")
else:
    print(f"Есть {failed} ошибок. Проверьте конфигурацию.\n")

# Show registered wake triggers
print("Зарегистрированные варианты пробуждения:\n")
ru_triggers = [t for t in WAKE_TRIGGERS if any(c in t for c in "яейиоауыё")]
en_triggers = [t for t in WAKE_TRIGGERS if ord(t[0]) < 256]

print(f"Русские ({len(ru_triggers)}):")
for trigger in ru_triggers:
    print(f"  {trigger}")

print(f"\nАнглийские ({len(en_triggers)}):")
for trigger in en_triggers:
    print(f"  {trigger}")

print("\nТестирование завершено.")
