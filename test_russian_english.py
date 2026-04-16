#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Russian commands with English responses
"""

# Simulate the command flow
test_commands = [
    "включи музыку",
    "play jazz",
    "открой Chrome",
    "какая погода",
    "play rock music",
]

# Manually show what happens
for cmd in test_commands:
    cmd_lower = cmd.lower()
    
    # Check intent
    if any(w in cmd_lower for w in ["открой", "запусти", "включи"]) and "музыку" not in cmd_lower:
        intent = "desktop"
    elif any(w in cmd_lower for w in ["музыку", "музыка", "поставь", "play"]):
        intent = "music"
    elif any(w in cmd_lower for w in ["погода"]):
        intent = "weather"
    else:
        intent = "unknown"
    
    # Expected result
    if intent == "music":
        response = "Playing track."
    elif intent == "desktop":
        response = "Opening."
    elif intent == "weather":
        response = "Sunny, 20°C."
    else:
        response = "Unknown."
    
    print(f"Command: '{cmd}'")
    print(f"  Intent: {intent}")
    print(f"  Response: {response}")
    print()
