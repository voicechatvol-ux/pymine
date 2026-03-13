"""
Chunk — чанк мира Minecraft

Чанк = 16x384x16 блоков (в 1.20.4, от Y=-64 до Y=320)
Чанк делится на 24 секции по 16x16x16 блоков
"""

import math
from typing import Optional, List
from ..protocol.types import Buffer
from .block import Block


class ChunkSection:
    """
    Секция чанка 16x16x16 блоков
    
    Хранит Block State ID для каждого блока
    """
    
    def __init__(self):
        # Массив 16x16x16 = 4096 блоков
        # Храним как плоский массив
        self.blocks: List[int] = [0] * 4096
        self.block_count: int = 0  # Количество не-воздушных блоков
    
    def get_block(self, x: int, y: int, z: int) -> int:
        """Получает block state ID по локальным координатам (0-15)"""
        return self.blocks[(y << 8) | (z << 4) | x]
    
    def set_block(self, x: int, y: int, z: int, state_id: int) -> None:
        """Устанавливает block state ID"""
        index = (y << 8) | (z << 4) | x
        self.blocks[index] = state_id
    
    @staticmethod
    def read_from(buf: Buffer) -> "ChunkSection":
        """
        Читает секцию чанка из буфера
        
        Формат:
            Short: block count
            PalettedContainer: block states
            PalettedContainer: biomes
        """
        section = ChunkSection()
        
        # Block count
        section.block_count = buf.read_short()
        
        # === Block States (PalettedContainer) ===
        section.blocks = ChunkSection._read_paletted_container(buf, 4096, 4)
        
        # === Biomes (PalettedContainer) ===
        # 4x4x4 = 64 biomes per section
        ChunkSection._read_paletted_container(buf, 64, 1)  # пропускаем
        
        return section
    
    @staticmethod
    def _read_paletted_container(buf: Buffer, total_entries: int, 
                                  min_bits: int) -> List[int]:
        """
        Читает PalettedContainer
        
        Формат:
            Byte: bits per entry
            Palette (зависит от bits per entry)
            VarInt: data array length
            Long[]: data array
        """
        bits_per_entry = buf.read_ubyte()
        
        result = [0] * total_entries
        
        if bits_per_entry == 0:
            # Single value palette — все блоки одинаковые
            value = buf.read_varint()
            result = [value] * total_entries
            
            # Data array (должен быть пустой, но читаем длину)
            data_length = buf.read_varint()
            if data_length > 0:
                buf.read(data_length * 8)
            
            return result
        
        # Direct или Indirect palette
        if total_entries == 4096:
            # Block states
            use_direct = (bits_per_entry > 8)
        else:
            # Biomes
            use_direct = (bits_per_entry > 3)
        
        palette = []
        if not use_direct:
            # Indirect palette — список значений
            palette_length = buf.read_varint()
            for _ in range(palette_length):
                palette.append(buf.read_varint())
        
        # Data array
        data_length = buf.read_varint()
        
        if data_length == 0:
            return result
        
        # Читаем массив long
        longs = []
        for _ in range(data_length):
            longs.append(buf.read_long())
        
        # Распаковываем блоки
        if bits_per_entry > 0:
            entries_per_long = 64 // bits_per_entry
            mask = (1 << bits_per_entry) - 1
            
            index = 0
            for long_val in longs:
                # Преобразуем в unsigned
                if long_val < 0:
                    long_val += (1 << 64)
                
                for j in range(entries_per_long):
                    if index >= total_entries:
                        break
                    
                    value = (long_val >> (j * bits_per_entry)) & mask
                    
                    if use_direct:
                        result[index] = value
                    else:
                        if value < len(palette):
                            result[index] = palette[value]
                    
                    index += 1
        
        return result


class ChunkColumn:
    """
    Колонка чанка — 24 секции (Y от -64 до 320)
    
    Координаты чанка: chunk_x, chunk_z
    Блоки: 16 * 384 * 16 = 98304 блока
    """
    
    # Минимальный Y в 1.20.4
    MIN_Y = -64
    MAX_Y = 320
    SECTIONS_COUNT = (MAX_Y - MIN_Y) // 16  # 24 секции
    
    def __init__(self, chunk_x: int, chunk_z: int):
        self.x: int = chunk_x
        self.z: int = chunk_z
        self.sections: List[Optional[ChunkSection]] = [None] * self.SECTIONS_COUNT
    
    def get_block(self, x: int, y: int, z: int) -> Block:
        """
        Получает блок по координатам ВНУТРИ чанка
        
        x, z: 0-15 (локальные координаты)
        y: -64 до 319 (абсолютные координаты)
        """
        # Определяем секцию
        section_index = (y - self.MIN_Y) >> 4  # // 16
        
        if section_index < 0 or section_index >= len(self.sections):
            return Block(0)  # воздух
        
        section = self.sections[section_index]
        if section is None:
            return Block(0)
        
        # Локальные координаты внутри секции
        local_y = (y - self.MIN_Y) & 0xF  # % 16
        
        state_id = section.get_block(x & 0xF, local_y, z & 0xF)
        return Block(state_id)
    
    @staticmethod
    def read_from(buf: Buffer, chunk_x: int, chunk_z: int) -> "ChunkColumn":
        """Читает данные чанка из буфера"""
        column = ChunkColumn(chunk_x, chunk_z)
        
        for i in range(column.SECTIONS_COUNT):
            if buf.remaining < 3:
                break
            
            try:
                section = ChunkSection.read_from(buf)
                column.sections[i] = section
            except Exception:
                break
        
        return column