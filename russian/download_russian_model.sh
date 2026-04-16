#!/bin/bash
# -*- coding: utf-8 -*-
# Download Russian Vosk model for Laysan

echo "Загрузка русской модели Vosk для Laysan"
echo ""

# Create models directory if not exists
if [ ! -d "models" ]; then
    echo "[*] Создание папки models..."
    mkdir -p models
fi

cd models

# Check if model already exists
if [ -d "vosk-model-ru-0.10" ]; then
    echo "[OK] Русская модель уже установлена!"
    echo "     Директория: $(pwd)/vosk-model-ru-0.10"
    cd ..
    exit 0
fi

# Download the model
echo "[*] Загрузка русской модели Vosk..."
echo "    Размер: ~44 МБ"
echo "    Источник: alphacephei.com"
echo ""

if command -v wget &> /dev/null; then
    echo "[>] Используем wget..."
    wget -q --show-progress https://alphacephei.com/vosk/models/vosk-model-ru-0.10.zip
    DOWNLOAD_SUCCESS=$?
elif command -v curl &> /dev/null; then
    echo "[>] Используем curl..."
    curl -L -o vosk-model-ru-0.10.zip https://alphacephei.com/vosk/models/vosk-model-ru-0.10.zip
    DOWNLOAD_SUCCESS=$?
else
    echo "[ERROR] Не найдены wget или curl"
    echo "       Пожалуйста, скачайте модель вручную:"
    echo "       https://alphacephei.com/vosk/models/vosk-model-ru-0.10.zip"
    cd ..
    exit 1
fi

if [ $DOWNLOAD_SUCCESS -ne 0 ]; then
    echo "[ERROR] Ошибка при загрузке"
    cd ..
    exit 1
fi

# Extract the model
echo ""
echo "[*] Распаковка архива..."
unzip -q vosk-model-ru-0.10.zip

if [ $? -ne 0 ]; then
    echo "[ERROR] Ошибка при распаковке"
    cd ..
    exit 1
fi

# Remove zip
rm vosk-model-ru-0.10.zip

echo "[OK] Распаковка успешна"

# Verify installation
cd ..

if [ -d "models/vosk-model-ru-0.10" ]; then
    echo ""
    echo "[OK] Русская модель установлена успешно!"
    echo ""
    echo "Теперь можно запустить:"
    echo "  python main.py"
    echo ""
    exit 0
else
    echo "[ERROR] Установка не удалась."
    exit 1
fi
