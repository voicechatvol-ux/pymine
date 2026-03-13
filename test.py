# test.py - проверка что всё работает

from pymine import Bot

print("✅ Импорт работает!")
print(f"Версия: {Bot.PROTOCOL_VERSION}")

# Создаём бота (без подключения)
bot = Bot()
print(f"Username: {bot.username}")
print(f"Position: {bot.position}")
print(f"Health: {bot.health}")

print("\n✅ Bot создан! Готов к подключению.")