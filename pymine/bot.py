"""
Bot - главный класс Minecraft бота
"""
import math
import threading
import hashlib
import time
import socket
from typing import Optional

from .protocol.connection import Connection
from .protocol.types import Buffer
from .protocol.varint import write_varint
from .events import EventEmitter
from .packets.handler import PacketHandler
from .packets.registry import PacketRegistry as P
from .entity.manager import EntityManager
from .inventory.inventory import Inventory
from .world.world import World
from .pathfinding.pathfinder import Pathfinder
from .pathfinding.path import Path
from .physics.physics import Physics
from .physics.player_state import PlayerState


class Bot(EventEmitter):
    """
    Minecraft бот для версии 1.20.4
    """
    
    PROTOCOL_VERSION = 765
    
    def __init__(self):
        super().__init__()
        
        # Соединение
        self.conn: Optional[Connection] = None
        self.packet_handler: Optional[PacketHandler] = None
        
        # Данные игрока
        self.username: str = ""
        self.uuid: bytes = b""
        self.entity_id: int = -1
        
        # Позиция
        self.x: float = 0.0
        self.y: float = 0.0
        self.z: float = 0.0
        self.yaw: float = 0.0
        self.pitch: float = 0.0

        # Физика
        self._velocity = [0.0, 0.0, 0.0]
        self._on_ground = True
        self._walking = False
        self._walk_target = None
        self._walk_callback = None
        self._sprinting = False
        
        # Состояние
        self.health: float = 20.0
        self.food: int = 20
        self.saturation: float = 5.0
        
        # Опыт
        self.experience_level: int = 0
        self.experience_total: int = 0
        
        # Способности
        self.can_fly: bool = False
        self.is_flying: bool = False
        self.is_invulnerable: bool = False
        self.fly_speed: float = 0.05
        self.walk_speed: float = 0.1
        self.gamemode: int = 0
        
        # Мир
        self.world_age: int = 0
        self.time_of_day: int = 0
        self.spawn_position: tuple = (0, 0, 0)
        
        # Инвентарь
        self.held_slot: int = 0

        # Сущности
        self.entities: EntityManager = EntityManager()

        # Инвентарь
        self.inventory: Inventory = Inventory()
        
        # Мир
        self.world: World = World()

        # Pathfinding
        self.pathfinder: Optional[Pathfinder] = None
        self._current_path: Optional[Path] = None
        self._walking: bool = False
        
        # Флаги
        self._running: bool = False
        self._spawned: bool = False
        self._dead: bool = False
    
    @property
    def position(self) -> tuple:
        return (self.x, self.y, self.z)
    
    @property
    def is_alive(self) -> bool:
        return self.health > 0
    
    @property
    def is_connected(self) -> bool:
        return self.conn is not None and self.conn.is_connected
    
    # ═══════════════════════════════════════════════════════════
    # ОСНОВНЫЕ МЕТОДЫ
    # ═══════════════════════════════════════════════════════════
    
    def connect(self, host: str, port: int = 25565, username: str = "PyMineBot") -> None:
        self.username = username
        print(f"[BOT] Подключаюсь к {host}:{port} как '{username}'...")
        
        self.conn = Connection(host, port)
        self.conn.connect()
        
        self.packet_handler = PacketHandler(self)
        self.pathfinder = Pathfinder(self.world)

        self.physics = Physics(self.world)
        self._player_state = PlayerState()
        
        self._do_handshake()
        self._do_login()
        self._do_configuration()
        
        self._running = True
        self._play_loop()
    
    def disconnect(self) -> None:
        self._running = False
        if self.conn:
            self.conn.close()
            self.conn = None
        self.emit("disconnect")
        print("[BOT] Отключён")
    
    def chat(self, message: str) -> None:
        if not self.is_connected:
            return
        
        buf = Buffer()
        buf.write_string(message)
        buf.write_long(int(time.time() * 1000))
        buf.write_long(0)
        buf.write_bool(False)
        buf.write_varint(0)
        buf.write(b"\x00\x00\x00")
        
        self.conn.send_packet(P.Play.Serverbound.CHAT_MESSAGE, bytes(buf))
        print(f"[BOT] Чат: {message}")
    
    def respawn(self) -> None:
        if not self.is_connected:
            return
        
        buf = Buffer()
        buf.write_varint(0)
        self.conn.send_packet(P.Play.Serverbound.CLIENT_STATUS, bytes(buf))
        print("[BOT] Запрос респавна...")
    
    def set_held_item(self, slot: int) -> None:
        """Выбирает слот в хотбаре (0-8)"""
        if not self.is_connected or slot < 0 or slot > 8:
            return
        
        buf = Buffer()
        buf.write_short(slot)
        self.conn.send_packet(P.Play.Serverbound.SET_HELD_ITEM, bytes(buf))
    
    def swing_arm(self, hand: int = 0) -> None:
        """Машет рукой (0 = главная, 1 = вторая)"""
        if not self.is_connected:
            return
        
        buf = Buffer()
        buf.write_varint(hand)
        self.conn.send_packet(P.Play.Serverbound.SWING_ARM, bytes(buf))
    
    # ═══════════════════════════════════════════════════════════
    # ДВИЖЕНИЕ
    # ═══════════════════════════════════════════════════════════
    
    def move_to(self, x: float, y: float, z: float) -> None:
        """Телепортируется в позицию (только отправка пакета)"""
        if not self.is_connected:
            return
        
        self.x, self.y, self.z = x, y, z
        
        buf = Buffer()
        buf.write_double(x)
        buf.write_double(y)
        buf.write_double(z)
        buf.write_bool(True)  # on ground
        
        self.conn.send_packet(P.Play.Serverbound.SET_PLAYER_POSITION, bytes(buf))
    
    def look_at(self, yaw: float, pitch: float) -> None:
        """Поворачивает голову"""
        if not self.is_connected:
            return
        
        self.yaw, self.pitch = yaw, pitch
        
        buf = Buffer()
        buf.write_float(yaw)
        buf.write_float(pitch)
        buf.write_bool(True)
        
        self.conn.send_packet(P.Play.Serverbound.SET_PLAYER_ROTATION, bytes(buf))
    
    # ═══════════════════════════════════════════════════════════
    # ВНУТРЕННИЕ МЕТОДЫ
    # ═══════════════════════════════════════════════════════════
    
    def _do_handshake(self) -> None:
        buf = Buffer()
        buf.write_varint(self.PROTOCOL_VERSION)
        buf.write_string(self.conn.host)
        buf.write_ushort(self.conn.port)
        buf.write_varint(2)
        self.conn.send_packet(0x00, bytes(buf))
    
    def _do_login(self) -> None:
        self.uuid = self._make_offline_uuid(self.username)
        
        buf = Buffer()
        buf.write_string(self.username)
        buf.write_uuid(self.uuid)
        self.conn.send_packet(0x00, bytes(buf))
        
        while True:
            packet_id, data = self.conn.recv_packet()
            buf = Buffer(data)
            
            if packet_id == 0x03:
                threshold = buf.read_varint()
                self.conn.set_compression(threshold)
                print(f"[BOT] Сжатие: {threshold}")
            elif packet_id == 0x02:
                self.uuid = buf.read_uuid()
                self.username = buf.read_string()
                print(f"[BOT] ✅ Логин: {self.username}")
                self.conn.send_packet(0x03, b"")
                return
            elif packet_id == 0x00:
                reason = buf.read_string()
                raise ConnectionError(f"Отказ: {reason}")
            elif packet_id == 0x01:
                raise NotImplementedError("Online-mode не поддерживается")
    
    def _do_configuration(self) -> None:
        print("[BOT] ⚙️  Configuration...")
        
        buf = Buffer()
        buf.write_string("en_US")
        buf.write_byte(16)
        buf.write_varint(0)
        buf.write_bool(True)
        buf.write_ubyte(0x7F)
        buf.write_varint(1)
        buf.write_bool(False)
        buf.write_bool(True)
        self.conn.send_packet(0x00, bytes(buf))
        
        brand = Buffer()
        brand.write_string("minecraft:brand")
        brand.write_string("pymine")
        self.conn.send_packet(0x01, bytes(brand))
        
        while True:
            packet_id, data = self.conn.recv_packet()
            if packet_id == 0x02:
                self.conn.send_packet(0x02, b"")
                print("[BOT] ✅ Configuration завершена")
                return
            elif packet_id == 0x0E:
                self.conn.send_packet(0x07, write_varint(0))
    
    def _play_loop(self) -> None:
        print("[BOT] 🎮 Игровой цикл запущен")
        self.conn.sock.settimeout(0.5)
        
        while self._running:
            try:
                packet_id, data = self.conn.recv_packet()
                self.packet_handler.handle(packet_id, data)
            except socket.timeout:
                continue
            except ConnectionError as e:
                print(f"[BOT] Соединение разорвано: {e}")
                self._running = False
            except Exception as e:
                print(f"[BOT] Ошибка: {e}")

    # ═══════════════════════════════════════════════════════════
    # ФИЗИКА И ДВИЖЕНИЕ (ИСПРАВЛЕННОЕ)
    # ═══════════════════════════════════════════════════════════
    
    GRAVITY = 0.08
    JUMP_VELOCITY = 0.42
    WALK_SPEED = 0.12
    
    def goto(self, x: float, y: float, z: float, callback=None) -> bool:
        """Идёт к точке с обходом препятствий"""
        # Останавливаем предыдущее движение
        self._walking = False
        time.sleep(0.1)
        
        self._walk_target = (x, y, z)
        self._walk_callback = callback
        self._walking = True
        
        def walk():
            self._walk_loop()
        
        threading.Thread(target=walk, daemon=True).start()
        return True
    
    def stop(self):
        self._walking = False
        self._walk_target = None
        self._velocity = [0.0, 0.0, 0.0]
    
    def _walk_loop(self):
        """Главный цикл движения"""
        TICK = 0.05
        
        stuck_ticks = 0
        last_x, last_z = self.x, self.z
        jump_cooldown = 0
        
        while self._walking and self._running and self._walk_target:
            tx, ty, tz = self._walk_target
            
            # Расстояние
            dx = tx - self.x
            dz = tz - self.z
            h_dist = math.sqrt(dx * dx + dz * dz)
            
            # Достигли?
            if h_dist < 1.0:
                self._walking = False
                self._velocity = [0.0, 0.0, 0.0]
                print("[WALK] ✅ Цель достигнута!")
                if self._walk_callback:
                    try:
                        self._walk_callback()
                    except:
                        pass
                return
            
            # Проверка застревания
            moved = math.sqrt((self.x - last_x)**2 + (self.z - last_z)**2)
            last_x, last_z = self.x, self.z
            
            if moved < 0.01:
                stuck_ticks += 1
            else:
                stuck_ticks = 0
            
            # Если застряли — пробуем прыгнуть или обойти
            need_jump = False
            
            if stuck_ticks > 5 and self._on_ground:
                # Проверяем что впереди
                check_x = self.x + (dx / h_dist) * 0.5
                check_z = self.z + (dz / h_dist) * 0.5
                bx = int(math.floor(check_x))
                by = int(math.floor(self.y))
                bz = int(math.floor(check_z))
                
                block_ahead = self.world.get_block(bx, by, bz)
                block_above = self.world.get_block(bx, by + 1, bz)
                block_top = self.world.get_block(bx, by + 2, bz)
                
                if block_ahead.is_solid and not block_above.is_solid and not block_top.is_solid:
                    # Блок на уровне ног — можно перепрыгнуть
                    need_jump = True
                elif block_ahead.is_solid and block_above.is_solid:
                    # Стена 2+ блока — обходим
                    stuck_ticks = 0
                    self._try_bypass(dx, dz, h_dist)
                    time.sleep(TICK)
                    continue
            
            if stuck_ticks > 60:
                print("[WALK] ⚠️ Полностью застрял")
                self._walking = False
                return
            
            # Направление к цели
            dir_x = dx / h_dist
            dir_z = dz / h_dist
            
            # Поворот
            self.yaw = math.degrees(math.atan2(-dir_x, dir_z))
            
            # Прыжок
            if need_jump and self._on_ground and jump_cooldown <= 0:
                self._velocity[1] = self.JUMP_VELOCITY
                self._on_ground = False
                jump_cooldown = 10  # Полсекунды кулдаун
            
            if jump_cooldown > 0:
                jump_cooldown -= 1
            
            # Ускорение
            speed = self.WALK_SPEED
            if self._on_ground:
                self._velocity[0] = dir_x * speed
                self._velocity[2] = dir_z * speed
            else:
                # В воздухе — чуть меньше контроля
                self._velocity[0] += dir_x * speed * 0.2
                self._velocity[2] += dir_z * speed * 0.2
                # Ограничиваем горизонтальную скорость в воздухе
                h_speed = math.sqrt(self._velocity[0]**2 + self._velocity[2]**2)
                if h_speed > speed:
                    self._velocity[0] *= speed / h_speed
                    self._velocity[2] *= speed / h_speed
            
            # Гравитация
            if not self._on_ground:
                self._velocity[1] -= self.GRAVITY
                # Терминальная скорость
                self._velocity[1] = max(self._velocity[1], -3.92)
            
            # Новая позиция
            new_x = self.x + self._velocity[0]
            new_y = self.y + self._velocity[1]
            new_z = self.z + self._velocity[2]
            
            # Коллизии
            new_x, new_y, new_z = self._resolve_collisions(
                self.x, self.y, self.z, new_x, new_y, new_z
            )
            
            # Применяем
            self.x = new_x
            self.y = new_y
            self.z = new_z
            
            # Отправляем серверу
            self._send_position_packet()
            
            time.sleep(TICK)
    
    def _try_bypass(self, dx: float, dz: float, dist: float):
        """Пробует обойти препятствие"""
        # Пробуем пойти перпендикулярно
        # Два варианта: влево или вправо
        perp_x1 = -dz / dist
        perp_z1 = dx / dist
        perp_x2 = dz / dist
        perp_z2 = -dx / dist
        
        # Пробуем влево
        check_x = self.x + perp_x1 * 1.5
        check_z = self.z + perp_z1 * 1.5
        bx, bz = int(math.floor(check_x)), int(math.floor(check_z))
        by = int(math.floor(self.y))
        
        if not self.world.get_block(bx, by, bz).is_solid:
            # Влево свободно — идём туда
            for _ in range(10):
                if not self._walking:
                    return
                self._velocity[0] = perp_x1 * self.WALK_SPEED
                self._velocity[2] = perp_z1 * self.WALK_SPEED
                
                new_x = self.x + self._velocity[0]
                new_z = self.z + self._velocity[2]
                new_y = self.y
                
                new_x, new_y, new_z = self._resolve_collisions(
                    self.x, self.y, self.z, new_x, new_y, new_z
                )
                
                self.x = new_x
                self.y = new_y
                self.z = new_z
                self._send_position_packet()
                time.sleep(0.05)
            return
        
        # Пробуем вправо
        check_x = self.x + perp_x2 * 1.5
        check_z = self.z + perp_z2 * 1.5
        bx, bz = int(math.floor(check_x)), int(math.floor(check_z))
        
        if not self.world.get_block(bx, by, bz).is_solid:
            for _ in range(10):
                if not self._walking:
                    return
                self._velocity[0] = perp_x2 * self.WALK_SPEED
                self._velocity[2] = perp_z2 * self.WALK_SPEED
                
                new_x = self.x + self._velocity[0]
                new_z = self.z + self._velocity[2]
                new_y = self.y
                
                new_x, new_y, new_z = self._resolve_collisions(
                    self.x, self.y, self.z, new_x, new_y, new_z
                )
                
                self.x = new_x
                self.y = new_y
                self.z = new_z
                self._send_position_packet()
                time.sleep(0.05)
    
    def _resolve_collisions(self, old_x, old_y, old_z, new_x, new_y, new_z):
        """Разрешает коллизии"""
        
        # === Y (вертикаль) ===
        if self._velocity[1] < 0:
            # Падаем
            by = int(math.floor(new_y))
            bx = int(math.floor(new_x))
            bz = int(math.floor(new_z))
            
            # Ищем пол
            ground = self.world.get_block(bx, by - 1, bz)
            feet = self.world.get_block(bx, by, bz)
            
            if ground.is_solid and not feet.is_solid:
                # Приземлились
                if new_y < float(by):
                    new_y = float(by)
                    self._velocity[1] = 0
                    self._on_ground = True
            elif ground.is_solid and feet.is_solid:
                # Внутри блока — выталкиваем вверх
                new_y = float(by + 1)
                self._velocity[1] = 0
                self._on_ground = True
            else:
                self._on_ground = False
                
                # Ищем пол ниже
                for check_y in range(by - 1, by - 5, -1):
                    g = self.world.get_block(bx, check_y - 1, bz)
                    f = self.world.get_block(bx, check_y, bz)
                    if g.is_solid and not f.is_solid:
                        if new_y <= float(check_y):
                            new_y = float(check_y)
                            self._velocity[1] = 0
                            self._on_ground = True
                        break
        
        elif self._velocity[1] > 0:
            # Прыгаем
            head_y = int(math.floor(new_y + 1.8))
            bx = int(math.floor(new_x))
            bz = int(math.floor(new_z))
            
            ceiling = self.world.get_block(bx, head_y, bz)
            if ceiling.is_solid:
                new_y = old_y
                self._velocity[1] = 0
            
            self._on_ground = False
        
        # === X (горизонталь) ===
        if abs(new_x - old_x) > 0.001:
            by = int(math.floor(new_y))
            bx_new = int(math.floor(new_x))
            bz_cur = int(math.floor(old_z))
            
            feet = self.world.get_block(bx_new, by, bz_cur)
            head = self.world.get_block(bx_new, by + 1, bz_cur)
            
            if feet.is_solid or head.is_solid:
                new_x = old_x
                self._velocity[0] = 0
        
        # === Z (горизонталь) ===
        if abs(new_z - old_z) > 0.001:
            by = int(math.floor(new_y))
            bx_cur = int(math.floor(new_x))
            bz_new = int(math.floor(new_z))
            
            feet = self.world.get_block(bx_cur, by, bz_new)
            head = self.world.get_block(bx_cur, by + 1, bz_new)
            
            if feet.is_solid or head.is_solid:
                new_z = old_z
                self._velocity[2] = 0
        
        # Финальная проверка on_ground
        if self._velocity[1] == 0:
            bx = int(math.floor(new_x))
            by = int(math.floor(new_y))
            bz = int(math.floor(new_z))
            ground = self.world.get_block(bx, by - 1, bz)
            if ground.is_solid:
                self._on_ground = True
        
        return new_x, new_y, new_z
    
    def _send_position_packet(self):
        """Отправляет позицию"""
        from .packets.registry import PacketRegistry as P
        
        buf = Buffer()
        buf.write_double(self.x)
        buf.write_double(self.y)
        buf.write_double(self.z)
        buf.write_float(self.yaw)
        buf.write_float(self.pitch)
        buf.write_bool(self._on_ground)
        
        self.conn.send_packet(P.Play.Serverbound.SET_PLAYER_POSITION_AND_ROTATION, bytes(buf))
    
    def jump(self):
        """Ручной прыжок"""
        if self._on_ground:
            self._velocity[1] = self.JUMP_VELOCITY
            self._on_ground = False
    
    def _make_offline_uuid(self, username: str) -> bytes:
        data = f"OfflinePlayer:{username}".encode("utf-8")
        digest = bytearray(hashlib.md5(data).digest())
        digest[6] = (digest[6] & 0x0F) | 0x30
        digest[8] = (digest[8] & 0x3F) | 0x80
        return bytes(digest)