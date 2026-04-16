# Русская поддержка Laysan

Все файлы для работы с русским языком в одной папке.

## Содержание

- **QUICK_START.md** - быстрый старт на русском (начните отсюда)
- **config_ru.py** - конфигурация русского языка
- **test_russian.py** - тестирование поддержки русского
- **SETUP_RUSSIAN.py** - проверка конфигурации
- **download_russian_model.ps1** - установка модели (Windows)
- **download_russian_model.sh** - установка модели (Linux/Mac)

## Быстрый старт

### 1. Загрузить модель

Windows:
```powershell
powershell -ExecutionPolicy Bypass -File download_russian_model.ps1
```

Linux/Mac:
```bash
bash download_russian_model.sh
```

### 2. Проверить конфиг
```bash
python SETUP_RUSSIAN.py
python test_russian.py
```

### 3. Запустить
```bash
python main.py
```

## Слово пробуждения

**"Ляйсан"** (или любой из его 15+ фонетических вариантов)

## Примеры команд

```
Ляйсан, открой Chrome
Ляйсан, включи музыку
Ляйсан, какая погода?
Ляйсан, скрин
Ляйсан, громче
Ляйсан, тише
```

## Решение проблем

Ляйсан не откликается?
```bash
python test_russian.py
```

Проверить конфигурацию:
```bash
python SETUP_RUSSIAN.py
```

Убедитесь, что русская модель загружена:
```bash
ls models/vosk-model-ru-0.10/
```
