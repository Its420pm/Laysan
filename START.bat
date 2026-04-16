@echo off
REM -*- coding: utf-8 -*-
REM Quick Start Script for Laysan Russian Language Support
REM Run this batch file to quickly set up or run Laysan

setlocal enabledelayedexpansion
chcp 65001 > nul

echo.
echo ========================================
echo   🇷🇺 LAYSAN RUSSIAN VOICE ASSISTANT 🎙️
echo ========================================
echo.

:menu
cls
echo.
echo 📋 ВЫБЕРИТЕ ДЕЙСТВИЕ:
echo.
echo   1) 🚀 Запустить Laysan (python main.py)
echo   2) 📥 Загрузить русскую модель
echo   3) ✅ Проверить конфигурацию
echo   4) 🧪 Протестировать систему
echo   5) 📚 Показать документацию
echo   6) ❌ Выход
echo.
set /p choice="Введите номер (1-6): "

if "%choice%"=="1" goto run_main
if "%choice%"=="2" goto download_model
if "%choice%"=="3" goto check_config
if "%choice%"=="4" goto test_system
if "%choice%"=="5" goto show_docs
if "%choice%"=="6" goto exit_script

echo Неверный выбор. Попробуйте снова.
timeout /t 2
goto menu

:run_main
cls
echo.
echo 🚀 Запуск Laysan...
echo Слово пробуждения: "Ляйсан"
echo.
python main.py
pause
goto menu

:download_model
cls
echo.
echo 📥 Загрузка русской модели Vosk...
echo (Это займет несколько минут, размер ~44 МБ)
echo.
powershell -ExecutionPolicy Bypass -File download_russian_model.ps1
echo.
pause
goto menu

:check_config
cls
echo.
echo ✅ Проверка конфигурации...
echo.
python SETUP_RUSSIAN.py
echo.
pause
goto menu

:test_system
cls
echo.
echo 🧪 Тестирование поддержки русского языка...
echo.
python test_russian.py
echo.
pause
goto menu

:show_docs
cls
echo.
echo 📚 ДОКУМЕНТАЦИЯ:
echo.
echo ✅ RUSSIAN.md              - Полная документация на русском
echo ✅ RUSSIAN_READY.md        - Быстрая справка
echo ✅ README_RUSSIAN.md       - Quick start
echo ✅ PROJECT_STATUS.md       - Статус проекта
echo ✅ COMPLETION_CHECKLIST.md - Список выполненных работ
echo.
echo Рекомендуемый порядок чтения:
echo 1. README_RUSSIAN.md       (начните здесь)
echo 2. RUSSIAN_READY.md        (примеры команд)
echo 3. RUSSIAN.md              (полная информация)
echo 4. PROJECT_STATUS.md       (архитектура)
echo.
pause
goto menu

:exit_script
echo.
echo До свидания! 👋
echo.
exit /b 0

REM End of batch script
