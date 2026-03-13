"""
World — мир Minecraft, хранит все чанки
"""

import math
from typing import Optional, Dict, Tuple
from .block import Block
from .chunk import ChunkColumn


class World:
    """
    Мир Minecraft — хранит загруженные чанки
    """
    
    def __init__(self):
        self._chunks: Dict[Tuple[int, int], ChunkColumn] = {}
    
    def get_chunk(self, chunk_x: int, chunk_z: int) -> Optional[ChunkColumn]:
        return self._chunks.get((chunk_x, chunk_z))
    
    def set_chunk(self, chunk: ChunkColumn) -> None:
        self._chunks[(chunk.x, chunk.z)] = chunk
    
    def remove_chunk(self, chunk_x: int, chunk_z: int) -> None:
        self._chunks.pop((chunk_x, chunk_z), None)
    
    def clear(self) -> None:
        self._chunks.clear()
    
    def get_block(self, x: int, y: int, z: int) -> Block:
        """Получает блок по мировым координатам"""
        chunk_x = x >> 4
        chunk_z = z >> 4
        
        chunk = self._chunks.get((chunk_x, chunk_z))
        if chunk is None:
            return Block(0)
        
        local_x = x & 0xF
        local_z = z & 0xF
        
        return chunk.get_block(local_x, y, local_z)
    
    def get_block_at(self, x: float, y: float, z: float) -> Block:
        """Получает блок по float координатам (как у игрока)"""
        return self.get_block(math.floor(x), math.floor(y), math.floor(z))
    
    def is_loaded(self, x: int, y: int, z: int) -> bool:
        chunk_x = x >> 4
        chunk_z = z >> 4
        return (chunk_x, chunk_z) in self._chunks
    
    def is_solid(self, x: int, y: int, z: int) -> bool:
        return self.get_block(x, y, z).is_solid
    
    def is_air(self, x: int, y: int, z: int) -> bool:
        return self.get_block(x, y, z).is_air
    
    def block_below(self, x: float, y: float, z: float) -> Block:
        """Блок под позицией игрока"""
        return self.get_block(math.floor(x), math.floor(y) - 1, math.floor(z))
    
    def block_at_feet(self, x: float, y: float, z: float) -> Block:
        """Блок на уровне ног"""
        return self.get_block(math.floor(x), math.floor(y), math.floor(z))
    
    def block_at_head(self, x: float, y: float, z: float) -> Block:
        """Блок на уровне головы"""
        return self.get_block(math.floor(x), math.floor(y) + 1, math.floor(z))
    
    def is_safe(self, x: float, y: float, z: float) -> bool:
        """Безопасно ли стоять в данной позиции"""
        bx, by, bz = math.floor(x), math.floor(y), math.floor(z)
        
        ground = self.get_block(bx, by - 1, bz)
        feet = self.get_block(bx, by, bz)
        head = self.get_block(bx, by + 1, bz)
        
        return ground.is_solid and not feet.is_solid and not head.is_solid
    
    def is_standable(self, x: int, y: int, z: int) -> bool:
        """Можно ли встать на блок (x, y, z)"""
        ground = self.get_block(x, y, z)
        feet = self.get_block(x, y + 1, z)
        head = self.get_block(x, y + 2, z)
        
        return ground.is_solid and not feet.is_solid and not head.is_solid
    
    def highest_block(self, x: int, z: int) -> int:
        """Высота самого верхнего твёрдого блока"""
        for y in range(319, -65, -1):
            if self.is_solid(x, y, z):
                return y
        return -64
    
    @property
    def loaded_chunks_count(self) -> int:
        return len(self._chunks)
    
    def __repr__(self) -> str:
        return f"World({len(self._chunks)} chunks)"