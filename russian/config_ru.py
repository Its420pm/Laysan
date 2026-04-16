# -*- coding: utf-8 -*-
"""
Configuration for Russian language support in Laysan
"""

# Primary language for speech recognition
LANGUAGE = "ru"

# Wake word variants for Russian
WAKE_WORDS_RU = [
    "ляйсан",
    "лейсан",
    "лаисан",
    "ласан",
    "лейсен",
    "лайсан",
    "лайсен",
]

WAKE_WORDS_EN = [
    "laysan",
    "laisan",
    "layzan",
]

# Russian command keywords
COMMANDS_RU = {
    "desktop": ["открой", "запусти", "включи", "я хочу"],
    "music": ["музыку", "поставь", "включи трек", "включи песню", "трек"],
    "weather": ["погода", "температура", "какая погода"],
    "alarm": ["будильник", "напомни", "поставь"],
    "game": ["игру", "поиграю", "включи игру"],
    "screenshot": ["скрин", "скриншот", "снимок"],
    "search": ["найди", "поищи", "найди в гугле"],
}

# Quick responses in Russian
QUICK_RESPONSES_RU = {
    "opening": ["Открываю", "Запускаю", "Включаю"],
    "playing": ["Включаю музыку", "Поехали", "Сейчас включу"],
    "checking": ["Проверяю", "Один момент", "Смотрю"],
    "ok": ["Окей", "Готово", "Ладно", "Слышу"],
    "yes": ["Да", "Конечно", "Слушаю"],
    "error": ["Ошибка", "Не получилось", "Попробую еще"],
    "loading": ["Загружаю", "Ожидайте", "Минутку"],
    "done": ["Готово", "Сделано", "Окончено"],
}

# Model paths
VOSK_MODELS = {
    "ru": "models/vosk-model-ru-0.10",
    "en": "models/vosk-model-en-us-0.22",
}
