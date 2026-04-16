# -*- coding: utf-8 -*-
# Download Russian Vosk model for Laysan (Windows)

Write-Host "Загрузка русской модели Vosk для Laysan"
Write-Host ""

# Create models directory if not exists
if (!(Test-Path "models")) {
    Write-Host "Создание папки models..."
    New-Item -ItemType Directory -Path "models" -Force | Out-Null
}

# Check if model already exists
if (Test-Path "models\vosk-model-ru-0.10") {
    Write-Host "[OK] Русская модель уже установлена!"
    Write-Host "Расположение: $(Resolve-Path 'models\vosk-model-ru-0.10')"
    exit 0
}

# Model URL
$modelUrl = "https://alphacephei.com/vosk/models/vosk-model-ru-0.10.zip"
$zipPath = "models\vosk-model-ru-0.10.zip"
$extractPath = "models"

Write-Host "[*] Загружаю русскую модель Vosk..."
Write-Host "    Размер: ~44 МБ"
Write-Host "    Источник: alphacephei.com"
Write-Host ""

# Download using PowerShell
try {
    Write-Host "[>] Загрузка..."
    
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.SecurityProtocolType]::Tls12
    
    $ProgressPreference = 'Continue'
    Invoke-WebRequest -Uri $modelUrl -OutFile $zipPath -ErrorAction Stop
    
    Write-Host "[OK] Загрузка завершена"
} catch {
    Write-Host "[ERROR] Ошибка при загрузке: $_"
    Write-Host ""
    Write-Host "    Пожалуйста, скачайте модель вручную:"
    Write-Host "    $modelUrl"
    exit 1
}

# Extract the model
Write-Host ""
Write-Host "[*] Распаковка архива..."

try {
    if (Get-Command Expand-Archive -ErrorAction SilentlyContinue) {
        Expand-Archive -Path $zipPath -DestinationPath $extractPath -ErrorAction Stop
    } else {
        [System.IO.Compression.ZipFile]::ExtractToDirectory($zipPath, $extractPath)
    }
    
    Write-Host "[OK] Распаковка успешна"
    
    # Remove zip
    Remove-Item $zipPath -Force
    Write-Host "[OK] Архив удален"
} catch {
    Write-Host "[ERROR] Ошибка при распаковке: $_"
    exit 1
}

# Verify installation
if (Test-Path "models\vosk-model-ru-0.10") {
    Write-Host ""
    Write-Host "[OK] Русская модель установлена успешно!"
    Write-Host ""
    Write-Host "Теперь можно запустить:"
    Write-Host "  python main.py"
    Write-Host ""
    exit 0
} else {
    Write-Host "[ERROR] Установка не удалась."
    exit 1
}
