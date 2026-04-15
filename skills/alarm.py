import datetime
import re
import time
import threading
import json
import os
import pygame
import tkinter as tk

ALARMS_FILE = "alarms.json"
alarms = []


# ========================
# 💾 Сохранение / загрузка
# ========================

def load_alarms():
    global alarms

    if os.path.exists(ALARMS_FILE):
        with open(ALARMS_FILE, "r") as f:
            data = json.load(f)
            alarms = [datetime.datetime.fromisoformat(t) for t in data]

            # запускаем все будильники заново
            for alarm_time in alarms:
                threading.Thread(target=wait_for_alarm, args=(alarm_time,), daemon=True).start()


def save_alarms():
    with open(ALARMS_FILE, "w") as f:
        json.dump([t.isoformat() for t in alarms], f)


# ========================
# ⏰ Установка будильника
# ========================

def parse_alarm_time(time_str: str) -> datetime.datetime:
    text = time_str.lower().strip()
    text = text.replace("at ", "").replace("to ", "").replace("for ", "")
    text = text.replace(".", "")

    # Direct 12-hour format with am/pm
    match = re.search(r'^(\d{1,2}):(\d{2})\s*(am|pm)$', text)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2))
        period = match.group(3)
        return datetime.datetime.strptime(f"{hour}:{minute} {period}", "%I:%M %p")

    # Hour-only 12-hour format
    match = re.search(r'^(\d{1,2})\s*(am|pm)$', text)
    if match:
        hour = int(match.group(1))
        minute = 0
        period = match.group(2)
        return datetime.datetime.strptime(f"{hour}:{minute} {period}", "%I:%M %p")

    # 24-hour format with colon
    match = re.search(r'^(\d{1,2}):(\d{2})$', text)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2))
        return datetime.datetime.strptime(f"{hour}:{minute}", "%H:%M")

    raise ValueError("Invalid time format")


def set_alarm(time_str):
    try:
        alarm_time = parse_alarm_time(time_str)
        now = datetime.datetime.now()

        alarm_time = alarm_time.replace(
            year=now.year,
            month=now.month,
            day=now.day
        )

        if alarm_time < now:
            alarm_time += datetime.timedelta(days=1)

        alarms.append(alarm_time)
        save_alarms()

        print(f"⏰ Alarm set for {alarm_time.strftime('%H:%M')}")

        threading.Thread(target=wait_for_alarm, args=(alarm_time,), daemon=True).start()

    except ValueError:
        print("❌ Invalid format. Use 07:30, 7:30 am, or 8 am")


# ========================
# ⏳ Ожидание
# ========================

def wait_for_alarm(alarm_time):
    while True:
        if datetime.datetime.now() >= alarm_time:
            trigger_alarm(alarm_time)
            break
        time.sleep(5)


# ========================
# 🚨 Срабатывание
# ========================

def trigger_alarm(alarm_time):
    print("🚨 WAKE UP!")

    # удаляем из списка
    if alarm_time in alarms:
        alarms.remove(alarm_time)
        save_alarms()

    # запускаем окно и звук в отдельных потоках
    threading.Thread(target=play_sound, daemon=True).start()
    show_popup()


# ========================
# 🔊 Звук
# ========================

def play_sound():
    pygame.init()
    pygame.mixer.init()

    pygame.mixer.music.load("alarm.mp3")
    pygame.mixer.music.set_volume(1.0)  # максимум громкости
    pygame.mixer.music.play(-1)  # бесконечно

    while True:
        time.sleep(1)


# ========================
# 🪟 Окно
# ========================

def show_popup():
    root = tk.Tk()
    root.title("JARVIS ALARM")
    root.geometry("300x150")

    label = tk.Label(root, text="🚨 WAKE UP!", font=("Arial", 20))
    label.pack(pady=20)

    def stop_alarm():
        root.destroy()
        pygame.mixer.music.stop()

    btn = tk.Button(root, text="STOP", command=stop_alarm)
    btn.pack()

    root.mainloop()