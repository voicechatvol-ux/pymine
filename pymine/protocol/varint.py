"""
Функции для работы с VarInt - специальный формат чисел в Minecraft
VarInt занимает от 1 до 5 байт в зависимости от значения
"""

from typing import Tuple


def write_varint(value: int) -> bytes:
    """
    Преобразует число в VarInt байты
    
    Пример:
        write_varint(1) -> b'\\x01'
        write_varint(300) -> b'\\xac\\x02'
    """
    # Отрицательные числа нужно преобразовать
    if value < 0:
        value += 1 << 32
    
    result = bytearray()
    
    while True:
        # Берём младшие 7 бит
        byte = value & 0x7F
        value >>= 7
        
        # Если есть ещё данные - ставим старший бит
        if value:
            byte |= 0x80
        
        result.append(byte)
        
        if not value:
            break
    
    return bytes(result)


def read_varint(data: bytes, offset: int = 0) -> Tuple[int, int]:
    """
    Читает VarInt из байтов
    
    Аргументы:
        data: байты для чтения
        offset: с какой позиции начинать
    
    Возвращает:
        (значение, сколько байт прочитано)
    
    Пример:
        read_varint(b'\\xac\\x02') -> (300, 2)
    """
    result = 0
    shift = 0
    size = 0
    
    while True:
        # Проверяем что не вышли за границы
        if offset + size >= len(data):
            raise ValueError("VarInt: неожиданный конец данных")
        
        byte = data[offset + size]
        result |= (byte & 0x7F) << shift
        size += 1
        
        # Если старший бит = 0, это последний байт
        if not (byte & 0x80):
            break
        
        shift += 7
        
        # VarInt не может быть больше 5 байт
        if shift >= 35:
            raise ValueError("VarInt слишком большой")
    
    # Преобразуем в знаковое число
    if result >= (1 << 31):
        result -= 1 << 32
    
    return result, size