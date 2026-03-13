"""
Buffer - удобный класс для чтения и записи данных пакетов
"""

import struct
from typing import Tuple
from .varint import write_varint, read_varint


class Buffer:
    """
    Буфер для работы с данными пакетов Minecraft
    
    Пример записи:
        buf = Buffer()
        buf.write_string("Hello")
        buf.write_int(42)
        data = bytes(buf)
    
    Пример чтения:
        buf = Buffer(data)
        name = buf.read_string()
        number = buf.read_int()
    """
    
    def __init__(self, data: bytes = b""):
        self.data = bytearray(data)
        self.pos = 0  # Позиция для чтения
    
    # ═══════════════════════════════════════════════════════
    # ЗАПИСЬ ДАННЫХ
    # ═══════════════════════════════════════════════════════
    
    def write(self, data: bytes) -> None:
        """Записывает сырые байты"""
        self.data.extend(data)
    
    def write_bool(self, value: bool) -> None:
        """Записывает булево значение (1 байт)"""
        self.data.append(1 if value else 0)
    
    def write_byte(self, value: int) -> None:
        """Записывает знаковый байт (-128 до 127)"""
        if value < 0:
            value += 256
        self.data.append(value & 0xFF)
    
    def write_ubyte(self, value: int) -> None:
        """Записывает беззнаковый байт (0 до 255)"""
        self.data.append(value & 0xFF)
    
    def write_short(self, value: int) -> None:
        """Записывает short (2 байта, знаковый)"""
        self.data.extend(struct.pack(">h", value))
    
    def write_ushort(self, value: int) -> None:
        """Записывает unsigned short (2 байта)"""
        self.data.extend(struct.pack(">H", value))
    
    def write_int(self, value: int) -> None:
        """Записывает int (4 байта)"""
        self.data.extend(struct.pack(">i", value))
    
    def write_long(self, value: int) -> None:
        """Записывает long (8 байт)"""
        self.data.extend(struct.pack(">q", value))
    
    def write_float(self, value: float) -> None:
        """Записывает float (4 байта)"""
        self.data.extend(struct.pack(">f", value))
    
    def write_double(self, value: float) -> None:
        """Записывает double (8 байт)"""
        self.data.extend(struct.pack(">d", value))
    
    def write_varint(self, value: int) -> None:
        """Записывает VarInt (1-5 байт)"""
        self.data.extend(write_varint(value))
    
    def write_string(self, value: str) -> None:
        """Записывает строку (VarInt длина + UTF-8 байты)"""
        encoded = value.encode("utf-8")
        self.write_varint(len(encoded))
        self.data.extend(encoded)
    
    def write_uuid(self, uuid_bytes: bytes) -> None:
        """Записывает UUID (16 байт)"""
        if len(uuid_bytes) != 16:
            raise ValueError("UUID должен быть 16 байт")
        self.data.extend(uuid_bytes)
    
    # ═══════════════════════════════════════════════════════
    # ЧТЕНИЕ ДАННЫХ
    # ═══════════════════════════════════════════════════════
    
    def read(self, length: int) -> bytes:
        """Читает указанное количество байт"""
        if self.pos + length > len(self.data):
            raise ValueError(f"Недостаточно данных: нужно {length}, есть {len(self.data) - self.pos}")
        result = bytes(self.data[self.pos:self.pos + length])
        self.pos += length
        return result
    
    def read_bool(self) -> bool:
        """Читает булево значение"""
        return self.read(1)[0] != 0
    
    def read_byte(self) -> int:
        """Читает знаковый байт"""
        value = self.data[self.pos]
        self.pos += 1
        return value if value < 128 else value - 256
    
    def read_ubyte(self) -> int:
        """Читает беззнаковый байт"""
        value = self.data[self.pos]
        self.pos += 1
        return value
    
    def read_short(self) -> int:
        """Читает short"""
        return struct.unpack(">h", self.read(2))[0]
    
    def read_ushort(self) -> int:
        """Читает unsigned short"""
        return struct.unpack(">H", self.read(2))[0]
    
    def read_int(self) -> int:
        """Читает int"""
        return struct.unpack(">i", self.read(4))[0]
    
    def read_long(self) -> int:
        """Читает long"""
        return struct.unpack(">q", self.read(8))[0]
    
    def read_float(self) -> float:
        """Читает float"""
        return struct.unpack(">f", self.read(4))[0]
    
    def read_double(self) -> float:
        """Читает double"""
        return struct.unpack(">d", self.read(8))[0]
    
    def read_varint(self) -> int:
        """Читает VarInt"""
        value, size = read_varint(bytes(self.data), self.pos)
        self.pos += size
        return value
    
    def read_string(self) -> str:
        """Читает строку"""
        length = self.read_varint()
        return self.read(length).decode("utf-8")
    
    def read_uuid(self) -> bytes:
        """Читает UUID (16 байт)"""
        return self.read(16)
    
    # ═══════════════════════════════════════════════════════
    # ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ
    # ═══════════════════════════════════════════════════════
    
    @property
    def remaining(self) -> int:
        """Сколько байт осталось прочитать"""
        return len(self.data) - self.pos
    
    def __bytes__(self) -> bytes:
        """Преобразует буфер в bytes"""
        return bytes(self.data)
    
    def __len__(self) -> int:
        """Длина данных"""
        return len(self.data)