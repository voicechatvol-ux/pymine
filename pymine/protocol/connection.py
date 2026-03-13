"""
Connection - TCP соединение с сервером Minecraft
Поддерживает сжатие пакетов (zlib)
"""

import socket
import zlib
from typing import Tuple, Optional

from .varint import write_varint, read_varint


class Connection:
    """
    Управляет TCP соединением с сервером Minecraft
    
    Пример:
        conn = Connection("localhost", 25565)
        conn.connect()
        conn.send_packet(0x00, data)
        packet_id, data = conn.recv_packet()
        conn.close()
    """
    
    def __init__(self, host: str, port: int, timeout: float = 30.0):
        """
        Аргументы:
            host: адрес сервера (IP или домен)
            port: порт сервера
            timeout: таймаут соединения в секундах
        """
        self.host = host
        self.port = port
        self.timeout = timeout
        
        self.sock: Optional[socket.socket] = None
        self.compression_threshold = -1  # -1 = сжатие выключено
    
    def connect(self) -> None:
        """Устанавливает TCP соединение с сервером"""
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect((self.host, self.port))
    
    def close(self) -> None:
        """Закрывает соединение"""
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
            self.sock = None
    
    def set_compression(self, threshold: int) -> None:
        """
        Включает сжатие пакетов
        
        Аргументы:
            threshold: минимальный размер пакета для сжатия
                      (пакеты меньше этого размера не сжимаются)
        """
        self.compression_threshold = threshold
    
    def send_packet(self, packet_id: int, data: bytes = b"") -> None:
        """
        Отправляет пакет серверу
        
        Аргументы:
            packet_id: ID пакета
            data: данные пакета (без ID)
        """
        # Формируем payload: ID пакета + данные
        packet_id_bytes = write_varint(packet_id)
        payload = packet_id_bytes + data
        
        if self.compression_threshold < 0:
            # Без сжатия: Length + Packet ID + Data
            packet = write_varint(len(payload)) + payload
        else:
            # Со сжатием
            if len(payload) >= self.compression_threshold:
                # Сжимаем
                compressed = zlib.compress(payload)
                # Data Length (несжатый размер) + Compressed Data
                inner = write_varint(len(payload)) + compressed
            else:
                # Не сжимаем (Data Length = 0)
                inner = write_varint(0) + payload
            
            # Packet Length + Inner
            packet = write_varint(len(inner)) + inner
        
        self.sock.sendall(packet)
    
    def recv_packet(self) -> Tuple[int, bytes]:
        """
        Получает пакет от сервера
        
        Возвращает:
            (packet_id, data) - ID пакета и его данные
        """
        # Читаем длину пакета
        length = self._read_varint_from_socket()
        
        if length <= 0:
            raise ValueError(f"Неверная длина пакета: {length}")
        
        # Читаем тело пакета
        raw = self._recv_exact(length)
        
        if self.compression_threshold < 0:
            # Без сжатия: сразу читаем ID и данные
            packet_id, consumed = read_varint(raw, 0)
            return packet_id, raw[consumed:]
        else:
            # Со сжатием: сначала Data Length
            data_length, consumed = read_varint(raw, 0)
            rest = raw[consumed:]
            
            if data_length == 0:
                # Пакет не сжат
                packet_id, c = read_varint(rest, 0)
                return packet_id, rest[c:]
            else:
                # Пакет сжат - распаковываем
                decompressed = zlib.decompress(rest)
                packet_id, c = read_varint(decompressed, 0)
                return packet_id, decompressed[c:]
    
    def _read_varint_from_socket(self) -> int:
        """Читает VarInt напрямую из сокета (побайтово)"""
        result = 0
        shift = 0
        
        while True:
            # Читаем 1 байт
            data = self.sock.recv(1)
            if not data:
                raise ConnectionError("Соединение закрыто сервером")
            
            byte = data[0]
            result |= (byte & 0x7F) << shift
            
            # Если старший бит = 0, это последний байт
            if not (byte & 0x80):
                break
            
            shift += 7
            if shift >= 35:
                raise ValueError("VarInt слишком большой")
        
        # Преобразуем в знаковое
        if result >= (1 << 31):
            result -= 1 << 32
        
        return result
    
    def _recv_exact(self, length: int) -> bytes:
        """Читает ровно length байт из сокета"""
        data = bytearray()
        
        while len(data) < length:
            chunk = self.sock.recv(length - len(data))
            if not chunk:
                raise ConnectionError("Соединение закрыто сервером")
            data.extend(chunk)
        
        return bytes(data)
    
    @property
    def is_connected(self) -> bool:
        """Проверяет активно ли соединение"""
        return self.sock is not None