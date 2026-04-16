#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup verification for Russian language support in Laysan
"""

import os

print("\nПроверка конфигурации русского языка в Laysan\n")

print("ШАГ 1: Проверка конфигурации\n")

# Check if listener is configured for Russian
listener_path = "core/listener.py"
if os.path.exists(listener_path):
    with open(listener_path, 'r', encoding='utf-8') as f:
        content = f.read()
        if 'PRIMARY_LANG   = "ru"' in content:
            print("   [OK] Основной язык: РУССКИЙ")
        else:
            print("   [WARN] Основной язык не русский - проверьте listener.py")
        
        if 'ляйсан' in content:
            print("   [OK] Русские варианты пробуждения: загружены")
        else:
            print("   [WARN] Русские варианты не найдены")

print("\nШАГ 2: Проверка моделей\n")

models_path = "models"
if os.path.exists(models_path):
    models = os.listdir(models_path)
    print(f"   Найдено моделей: {len(models)}")
    
    if "vosk-model-ru-0.10" in models:
        print("   [OK] Русская модель Vosk: УСТАНОВЛЕНА")
    else:
        print("   [ERROR] Русская модель Vosk: НЕ НАЙДЕНА")
        print("\n   Скачайте отсюда:")
        print("   https://alphacephei.com/vosk/models/vosk-model-ru-0.10.zip")
        print("\n   Команды для загрузки:")
        print("   cd models")
        print("   wget https://alphacephei.com/vosk/models/vosk-model-ru-0.10.zip")
        print("   unzip vosk-model-ru-0.10.zip")
        print("   cd ..")
else:
    print("   [ERROR] Папка models не найдена!")
    print("   Создайте: mkdir models")

print("\nШАГ 3: Тестирование\n")

print("   Запустите тест:")
print("   python test_russian.py\n")

print("ШАГ 4: Запуск Laysan\n")

print("   Запустите основную программу:")
print("   python main.py\n")

print("СЛОВО ПРОБУЖДЕНИЯ: ЛЯЙСАН\n")

print("-" * 60)
print("Примеры команд:")
print("")
print("Ляйсан, открой Chrome")
print("Ляйсан, включи музыку")
print("Ляйсан, какая погода?")
print("Ляйсан, скрин")
print("Ляйсан, громче")
print("Ляйсан, тише")
print("-" * 60 + "\n")

print("СПЕЦИАЛЬНЫЕ ФАЙЛЫ:\n")
print("   QUICK_START.md - быстрый старт")
print("   config_ru.py - конфигурация русского языка")
print("   test_russian.py - тестирование поддержки русского\n")

print("ПОМОЩЬ:\n")
print("   Если Ляйсан не откликается:")
print("   1. Проверьте, что русская модель загружена")
print("   2. Убедитесь PRIMARY_LANG = 'ru' в listener.py")
print("   3. Говорите четче и медленнее")
print("   4. Проверьте микрофон: python test_russian.py\n")

print("Готово. Laysan готова к общению на русском языке.\n")
