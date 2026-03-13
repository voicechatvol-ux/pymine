"""
PyMine - Python библиотека для создания Minecraft ботов

Пример использования:
    from pymine import Bot
    
    bot = Bot()
    
    @bot.on("spawn")
    def on_spawn():
        bot.chat("Привет!")
    
    bot.connect("localhost", 25565, "MyBot")
"""

from .bot import Bot
from .events import EventEmitter

__version__ = "0.1.0"
__author__ = "You"

__all__ = ["Bot", "EventEmitter"]