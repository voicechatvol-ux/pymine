from pymine import Bot
import math
import threading
import time

bot = Bot()


@bot.on("spawn")
def on_spawn():
    print(f"🎉 Спавн: ({bot.x:.1f}, {bot.y:.1f}, {bot.z:.1f})")
    bot.chat("!come !stop !jump")


@bot.on("death")
def on_death():
    bot.respawn()


@bot.on("chat")
def on_chat(msg):
    print(f"[CHAT] {msg}")
    
    if "!come" in msg:
        p = bot.entities.nearest(bot.x, bot.y, bot.z, "player")
        if p:
            d = p.distance_to(bot.x, bot.y, bot.z)
            bot.chat(f"Иду! ({d:.1f}м)")
            bot.goto(p.x, p.y, p.z, lambda: bot.chat("Пришёл!"))
        else:
            bot.chat("Не вижу")
    
    elif "!stop" in msg:
        bot.stop()
        bot.chat("Стоп")
    
    elif "!jump" in msg:
        bot.jump()
    
    elif "!goto " in msg:
        try:
            parts = msg.split("!goto ")[1].split()
            x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
            bot.goto(x, y, z)
        except:
            pass


def status():
    time.sleep(3)
    while bot._running:
        if bot._walking:
            target = bot._walk_target
            if target:
                dx = target[0] - bot.x
                dz = target[2] - bot.z
                dist = math.sqrt(dx*dx + dz*dz)
                print(f"[POS] ({bot.x:.1f}, {bot.y:.1f}, {bot.z:.1f}) "
                      f"v=({bot._velocity[0]:.2f},{bot._velocity[1]:.2f},{bot._velocity[2]:.2f}) "
                      f"g={bot._on_ground} dist={dist:.1f}")
        time.sleep(1)


threading.Thread(target=status, daemon=True).start()


if __name__ == "__main__":
    try:
        bot.connect("localhost", 58100, "PyBot")
    except KeyboardInterrupt:
        pass
    finally:
        bot.disconnect()