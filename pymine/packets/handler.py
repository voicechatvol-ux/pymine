"""
Обработчик пакетов Play state
"""

from typing import TYPE_CHECKING
from ..protocol.types import Buffer
from ..entity.entity import Entity
from .registry import PacketRegistry as P, PACKET_NAMES
from ..inventory.item import Slot
from ..world.chunk import ChunkColumn

if TYPE_CHECKING:
    from ..bot import Bot


class PacketHandler:
    """Обрабатывает входящие пакеты Play state"""
    
    def __init__(self, bot: "Bot"):
        self.bot = bot
    
    def handle(self, packet_id: int, data: bytes) -> None:
        handler_name = f"_handle_{packet_id:02x}"
        handler = getattr(self, handler_name, None)
        
        if handler:
            try:
                handler(data)
            except Exception as e:
                name = PACKET_NAMES.get(packet_id, "Unknown")
                # Не спамим ошибками для некритичных пакетов
                pass
    
    # ═══════════════════════════════════════════════════════════
    # КРИТИЧЕСКИЕ ПАКЕТЫ (требуют ответа)
    # ═══════════════════════════════════════════════════════════
    
    def _handle_24(self, data: bytes) -> None:
        """Keep Alive"""
        if len(data) >= 8:
            self.bot.conn.send_packet(P.Play.Serverbound.KEEP_ALIVE, data[:8])
    
    def _handle_33(self, data: bytes) -> None:
        """Ping"""
        if len(data) >= 4:
            self.bot.conn.send_packet(P.Play.Serverbound.PONG, data[:4])
    
    def _handle_0c(self, data: bytes) -> None:
        """Chunk Batch Finished"""
        buf = Buffer()
        buf.write_float(20.0)
        self.bot.conn.send_packet(P.Play.Serverbound.CHUNK_BATCH_RECEIVED, bytes(buf))
    
    def _handle_3e(self, data: bytes) -> None:
        """Synchronize Player Position — сервер корректирует позицию"""
        if len(data) < 33:
            return
        
        buf = Buffer(data)
        x = buf.read_double()
        y = buf.read_double()
        z = buf.read_double()
        yaw = buf.read_float()
        pitch = buf.read_float()
        flags = buf.read_byte()
        teleport_id = buf.read_varint()
        
        # Применяем позицию (флаги указывают относительные значения)
        if flags & 0x01:
            self.bot.x += x
        else:
            self.bot.x = x
        
        if flags & 0x02:
            self.bot.y += y
        else:
            self.bot.y = y
        
        if flags & 0x04:
            self.bot.z += z
        else:
            self.bot.z = z
        
        if flags & 0x08:
            self.bot.yaw += yaw
        else:
            self.bot.yaw = yaw
        
        if flags & 0x10:
            self.bot.pitch += pitch
        else:
            self.bot.pitch = pitch
        
        # Подтверждаем
        confirm = Buffer()
        confirm.write_varint(teleport_id)
        self.bot.conn.send_packet(P.Play.Serverbound.CONFIRM_TELEPORTATION, bytes(confirm))
        
        # Сбрасываем скорость после телепорта
        self.bot._velocity = [0.0, 0.0, 0.0]
        self.bot._on_ground = True
        
        if not self.bot._spawned:
            self.bot._spawned = True
            self.bot._dead = False
            print(f"[BOT] ✅ Спавн: x={self.bot.x:.1f} y={self.bot.y:.1f} z={self.bot.z:.1f}")
            self.bot.emit("spawn")
        else:
            self.bot.emit("teleport", self.bot.x, self.bot.y, self.bot.z)
    
    def _handle_44(self, data: bytes) -> None:
        """Add Resource Pack"""
        if len(data) >= 16:
            uuid = data[:16]
            buf = Buffer()
            buf.write_uuid(uuid)
            buf.write_varint(3)
            self.bot.conn.send_packet(P.Play.Serverbound.RESOURCE_PACK_RESPONSE, bytes(buf))
    
    def _handle_67(self, data: bytes) -> None:
        """Start Configuration"""
        print("[BOT] ⚙️  Re-configuration...")
        self.bot.conn.send_packet(P.Play.Serverbound.ACKNOWLEDGE_CONFIGURATION, b"")
        self.bot._do_configuration()
    
    # ═══════════════════════════════════════════════════════════
    # СОСТОЯНИЕ ИГРОКА
    # ═══════════════════════════════════════════════════════════
    
    def _handle_29(self, data: bytes) -> None:
        """Login Play"""
        if len(data) >= 4:
            buf = Buffer(data)
            self.bot.entity_id = buf.read_int()
            self.bot.entities.set_bot_entity_id(self.bot.entity_id)
            print(f"[BOT] Entity ID: {self.bot.entity_id}")
            self.bot.emit("login_play", self.bot.entity_id)
    
    def _handle_5b(self, data: bytes) -> None:
        """Set Health"""
        if len(data) < 6:
            return
        
        buf = Buffer(data)
        self.bot.health = buf.read_float()
        self.bot.food = buf.read_varint()
        if buf.remaining >= 4:
            self.bot.saturation = buf.read_float()
        
        print(f"[BOT] ❤️  HP={self.bot.health:.1f} 🍖={self.bot.food}")
        self.bot.emit("health", self.bot.health, self.bot.food)
        
        if self.bot.health <= 0 and not self.bot._dead:
            self.bot._dead = True
            self.bot._spawned = False
            print("[BOT] 💀 Умер!")
            self.bot.emit("death")
    
    def _handle_5a(self, data: bytes) -> None:
        """Set Experience"""
        if len(data) < 6:
            return
        
        buf = Buffer(data)
        bar = buf.read_float()
        level = buf.read_varint()
        total = buf.read_varint()
        
        self.bot.experience_level = level
        self.bot.experience_total = total
        self.bot.emit("experience", level, total)
    
    def _handle_36(self, data: bytes) -> None:
        """Player Abilities"""
        if len(data) >= 1:
            buf = Buffer(data)
            flags = buf.read_byte()
            self.bot.can_fly = bool(flags & 0x04)
            self.bot.is_flying = bool(flags & 0x02)
            self.bot.is_invulnerable = bool(flags & 0x01)
            if buf.remaining >= 8:
                self.bot.fly_speed = buf.read_float()
                self.bot.walk_speed = buf.read_float()
            self.bot.emit("abilities", flags)
    
    def _handle_45(self, data: bytes) -> None:
        """Respawn"""
        self.bot._spawned = False
        self.bot._dead = False
        self.bot.entities.clear()
        print("[BOT] 🔄 Respawn...")
        self.bot.emit("respawn")
    
    # ═══════════════════════════════════════════════════════════
    # СУЩНОСТИ
    # ═══════════════════════════════════════════════════════════
    
    def _handle_01(self, data: bytes) -> None:
        """Spawn Entity"""
        buf = Buffer(data)
        entity_id = buf.read_varint()
        uuid = buf.read_uuid()
        entity_type = buf.read_varint()
        x = buf.read_double()
        y = buf.read_double()
        z = buf.read_double()
        pitch = buf.read_byte() * (360.0 / 256.0)
        yaw = buf.read_byte() * (360.0 / 256.0)
        head_yaw = buf.read_byte() * (360.0 / 256.0)
        
        entity = Entity(entity_id, uuid, entity_type, x, y, z)
        entity.pitch = pitch
        entity.yaw = yaw
        entity.head_yaw = head_yaw
        
        # Читаем data и velocity если есть
        if buf.remaining >= 4:
            buf.read_varint()  # data
        if buf.remaining >= 6:
            entity.velocity_x = buf.read_short() / 8000.0
            entity.velocity_y = buf.read_short() / 8000.0
            entity.velocity_z = buf.read_short() / 8000.0
        
        self.bot.entities.add(entity)
        self.bot.emit("entity_spawn", entity)
    
    def _handle_02(self, data: bytes) -> None:
        """Spawn Experience Orb"""
        buf = Buffer(data)
        entity_id = buf.read_varint()
        x = buf.read_double()
        y = buf.read_double()
        z = buf.read_double()
        
        entity = Entity(entity_id, b"\x00" * 16, 35, x, y, z)  # 35 = XP Orb
        self.bot.entities.add(entity)
    
    def _handle_40(self, data: bytes) -> None:
        """Remove Entities"""
        buf = Buffer(data)
        count = buf.read_varint()
        removed_ids = []
        
        for _ in range(count):
            eid = buf.read_varint()
            removed = self.bot.entities.remove(eid)
            if removed:
                removed_ids.append(eid)
        
        if removed_ids:
            self.bot.emit("entity_remove", removed_ids)
    
    def _handle_2c(self, data: bytes) -> None:
        """Update Entity Position"""
        buf = Buffer(data)
        entity_id = buf.read_varint()
        dx = buf.read_short() / 4096.0
        dy = buf.read_short() / 4096.0
        dz = buf.read_short() / 4096.0
        on_ground = buf.read_bool()
        
        entity = self.bot.entities.get(entity_id)
        if entity:
            entity.apply_delta(dx, dy, dz)
            entity.on_ground = on_ground
            self.bot.emit("entity_move", entity)
    
    def _handle_2d(self, data: bytes) -> None:
        """Update Entity Position and Rotation"""
        buf = Buffer(data)
        entity_id = buf.read_varint()
        dx = buf.read_short() / 4096.0
        dy = buf.read_short() / 4096.0
        dz = buf.read_short() / 4096.0
        yaw = buf.read_byte() * (360.0 / 256.0)
        pitch = buf.read_byte() * (360.0 / 256.0)
        on_ground = buf.read_bool()
        
        entity = self.bot.entities.get(entity_id)
        if entity:
            entity.apply_delta(dx, dy, dz)
            entity.yaw = yaw
            entity.pitch = pitch
            entity.on_ground = on_ground
            self.bot.emit("entity_move", entity)
    
    def _handle_2e(self, data: bytes) -> None:
        """Update Entity Rotation"""
        buf = Buffer(data)
        entity_id = buf.read_varint()
        yaw = buf.read_byte() * (360.0 / 256.0)
        pitch = buf.read_byte() * (360.0 / 256.0)
        on_ground = buf.read_bool()
        
        entity = self.bot.entities.get(entity_id)
        if entity:
            entity.yaw = yaw
            entity.pitch = pitch
            entity.on_ground = on_ground
    
    def _handle_46(self, data: bytes) -> None:
        """Set Head Rotation"""
        buf = Buffer(data)
        entity_id = buf.read_varint()
        head_yaw = buf.read_byte() * (360.0 / 256.0)
        
        entity = self.bot.entities.get(entity_id)
        if entity:
            entity.head_yaw = head_yaw
    
    def _handle_58(self, data: bytes) -> None:
        """Set Entity Velocity"""
        buf = Buffer(data)
        entity_id = buf.read_varint()
        vx = buf.read_short() / 8000.0
        vy = buf.read_short() / 8000.0
        vz = buf.read_short() / 8000.0
        
        entity = self.bot.entities.get(entity_id)
        if entity:
            entity.velocity_x = vx
            entity.velocity_y = vy
            entity.velocity_z = vz
    
    def _handle_6d(self, data: bytes) -> None:
        """Teleport Entity"""
        buf = Buffer(data)
        entity_id = buf.read_varint()
        x = buf.read_double()
        y = buf.read_double()
        z = buf.read_double()
        yaw = buf.read_byte() * (360.0 / 256.0)
        pitch = buf.read_byte() * (360.0 / 256.0)
        on_ground = buf.read_bool()
        
        entity = self.bot.entities.get(entity_id)
        if entity:
            entity.update_position(x, y, z)
            entity.yaw = yaw
            entity.pitch = pitch
            entity.on_ground = on_ground
            self.bot.emit("entity_move", entity)
    
    # ═══════════════════════════════════════════════════════════
    # ЧАТ
    # ═══════════════════════════════════════════════════════════
    
    def _handle_69(self, data: bytes) -> None:
        """System Chat Message"""
        try:
            buf = Buffer(data)
            message = buf.read_string()
            overlay = buf.read_bool() if buf.remaining >= 1 else False
            self.bot.emit("system_chat", message, overlay)
            if not overlay:
                self.bot.emit("chat", message)
        except:
            pass
    
    def _handle_37(self, data: bytes) -> None:
        """Player Chat Message"""
        try:
            buf = Buffer(data)
            buf.read_uuid()
            buf.read_varint()
            has_sig = buf.read_bool()
            if has_sig:
                buf.read(256)
            message = buf.read_string()
            self.bot.emit("player_chat", message)
            self.bot.emit("chat", message)
        except:
            pass
    
    def _handle_1c(self, data: bytes) -> None:
        """Disguised Chat Message"""
        try:
            buf = Buffer(data)
            message = buf.read_string()
            self.bot.emit("chat", message)
        except:
            pass
    
    # ═══════════════════════════════════════════════════════════
    # МИР
    # ═══════════════════════════════════════════════════════════
    
    def _handle_62(self, data: bytes) -> None:
        """Update Time"""
        if len(data) >= 16:
            buf = Buffer(data)
            self.bot.world_age = buf.read_long()
            self.bot.time_of_day = buf.read_long() % 24000
            self.bot.emit("time", self.bot.time_of_day)
    
    def _handle_20(self, data: bytes) -> None:
        """Game Event"""
        if len(data) >= 2:
            buf = Buffer(data)
            event = buf.read_ubyte()
            value = buf.read_float() if buf.remaining >= 4 else 0
            self.bot.emit("game_event", event, value)
            if event == 3:
                self.bot.gamemode = int(value)
                self.bot.emit("gamemode", self.bot.gamemode)
    
    def _handle_51(self, data: bytes) -> None:
        """Set Held Item"""
        if len(data) >= 1:
            buf = Buffer(data)
            self.bot.held_slot = buf.read_byte()
            self.bot.emit("held_slot", self.bot.held_slot)
    
        # ═══════════════════════════════════════════════════════════
    # ИНВЕНТАРЬ
    # ═══════════════════════════════════════════════════════════
    
    def _handle_13(self, data: bytes) -> None:
        """Set Container Content — содержимое контейнера"""
        buf = Buffer(data)
        window_id = buf.read_ubyte()
        state_id = buf.read_varint()
        count = buf.read_varint()
        
        slots = []
        for _ in range(count):
            try:
                slot = Slot.read_from(buf)
                slots.append(slot)
            except:
                slots.append(Slot())
        
        # Window 0 = инвентарь игрока
        if window_id == 0:
            self.bot.inventory.set_all_slots(slots)
            self.bot.emit("inventory_update")
            
            # Логируем
            items = self.bot.inventory.items()
            if items:
                print(f"[BOT] 🎒 Инвентарь: {len(items)} предметов")
    
    def _handle_15(self, data: bytes) -> None:
        """Set Container Slot — один слот изменился"""
        buf = Buffer(data)
        window_id = buf.read_byte()
        state_id = buf.read_varint()
        slot_index = buf.read_short()
        
        try:
            slot = Slot.read_from(buf)
        except:
            slot = Slot()
        
        # Window -1 = курсор, 0 = инвентарь
        if window_id == 0 and 0 <= slot_index < 46:
            self.bot.inventory.set_slot(slot_index, slot)
            self.bot.emit("slot_update", slot_index, slot)
    
    # ═══════════════════════════════════════════════════════════
    # МИР / ЧАНКИ
    # ═══════════════════════════════════════════════════════════
    
    def _handle_25(self, data: bytes) -> None:
        """Chunk Data and Update Light"""
        if len(data) < 12:
            return
        
        buf = Buffer(data)
        chunk_x = buf.read_int()
        chunk_z = buf.read_int()
        
        # Heightmaps (NBT) — пропускаем
        try:
            nbt_tag = buf.read_ubyte()
            if nbt_tag == 0x0A:
                Slot._skip_nbt_compound(buf)
        except:
            return
        
        # Chunk data
        data_size = buf.read_varint()
        
        if data_size <= 0 or buf.remaining < data_size:
            return
        
        chunk_data = buf.read(data_size)
        chunk_buf = Buffer(chunk_data)
        
        try:
            chunk = ChunkColumn.read_from(chunk_buf, chunk_x, chunk_z)
            self.bot.world.set_chunk(chunk)
            self.bot.emit("chunk_load", chunk_x, chunk_z)
        except Exception as e:
            pass  # Ошибка парсинга чанка — игнорируем
    
    def _handle_1f(self, data: bytes) -> None:
        """Unload Chunk"""
        if len(data) >= 8:
            buf = Buffer(data)
            # В 1.20.4 Unload Chunk: chunk_z(int) + chunk_x(int)
            chunk_z = buf.read_int()
            chunk_x = buf.read_int()
            self.bot.world.remove_chunk(chunk_x, chunk_z)
            self.bot.emit("chunk_unload", chunk_x, chunk_z)
    
    def _handle_09(self, data: bytes) -> None:
        """Block Update — один блок изменился"""
        if len(data) < 9:
            return
        
        buf = Buffer(data)
        # Position encoded as long
        pos_long = buf.read_long()
        
        x = pos_long >> 38
        y = pos_long & 0xFFF
        z = (pos_long >> 12) & 0x3FFFFFF
        
        # Sign extend
        if x >= (1 << 25): x -= (1 << 26)
        if y >= (1 << 11): y -= (1 << 12)
        if z >= (1 << 25): z -= (1 << 26)
        
        block_state = buf.read_varint()
        
        # Обновляем блок в чанке
        chunk_x = x >> 4
        chunk_z = z >> 4
        chunk = self.bot.world.get_chunk(chunk_x, chunk_z)
        
        if chunk:
            section_index = (y - chunk.MIN_Y) >> 4
            if 0 <= section_index < len(chunk.sections):
                section = chunk.sections[section_index]
                if section:
                    local_x = x & 0xF
                    local_y = (y - chunk.MIN_Y) & 0xF
                    local_z = z & 0xF
                    section.set_block(local_x, local_y, local_z, block_state)
        
        self.bot.emit("block_update", x, y, z, block_state)
    
    # ═══════════════════════════════════════════════════════════
    # ОТКЛЮЧЕНИЕ
    # ═══════════════════════════════════════════════════════════
    
    def _handle_1b(self, data: bytes) -> None:
        """Disconnect"""
        reason = "Unknown"
        try:
            buf = Buffer(data)
            reason = buf.read_string()
        except:
            try:
                reason = data.decode("utf-8", errors="replace")
            except:
                pass
        
        print(f"[BOT] ❌ Кик: {reason[:200]}")
        self.bot.emit("kick", reason)
        self.bot._running = False