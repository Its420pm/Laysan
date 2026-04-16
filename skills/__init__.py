"""
Skills package for Laysan voice assistant.
Each skill module has a handle() function that accepts an action dict.
"""

from . import alarm
from . import desktop
from . import game_mode
from . import locationinfo
from . import music
from . import screen_control
from . import web_search

__all__ = [
    "alarm",
    "desktop",
    "game_mode",
    "locationinfo",
    "music",
    "screen_control", 
    "web_search"
]
