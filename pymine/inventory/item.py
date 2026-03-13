"""
Item и Slot — предметы в Minecraft
"""

from typing import Optional, Dict, Any
from ..protocol.types import Buffer


class Item:
    """Предмет в Minecraft"""
    
    def __init__(self, item_id: int, count: int = 1, nbt: Optional[bytes] = None):
        self.id: int = item_id
        self.count: int = count
        self.nbt: Optional[bytes] = nbt
    
    @property
    def is_empty(self) -> bool:
        return self.id <= 0 or self.count <= 0
    
    def __repr__(self) -> str:
        return f"Item(id={self.id}, count={self.count})"
    
    def __eq__(self, other) -> bool:
        if isinstance(other, Item):
            return self.id == other.id
        return False


class Slot:
    """
    Слот инвентаря — может содержать предмет или быть пустым
    
    Формат слота в протоколе 1.20.4:
        Boolean: есть ли предмет
        Если true:
            VarInt: Item ID
            Byte: Count
            NBT: данные (TAG_Compound или TAG_End)
    """
    
    def __init__(self, item: Optional[Item] = None):
        self.item: Optional[Item] = item
    
    @property
    def is_empty(self) -> bool:
        return self.item is None or self.item.is_empty
    
    @property
    def item_id(self) -> int:
        return self.item.id if self.item else 0
    
    @property
    def count(self) -> int:
        return self.item.count if self.item else 0
    
    @staticmethod
    def read_from(buf: Buffer) -> "Slot":
        """Читает слот из буфера"""
        present = buf.read_bool()
        
        if not present:
            return Slot(None)
        
        item_id = buf.read_varint()
        count = buf.read_byte()
        
        # NBT данные — читаем TAG type
        # 0x00 = TAG_End (нет данных)
        # 0x0A = TAG_Compound (есть данные)
        nbt_data = None
        if buf.remaining > 0:
            tag_type = buf.read_ubyte()
            if tag_type == 0x0A:
                # TAG_Compound — нужно прочитать до конца
                # Пока просто пропускаем NBT
                nbt_data = Slot._skip_nbt_compound(buf)
        
        item = Item(item_id, count, nbt_data)
        return Slot(item)
    
    @staticmethod
    def _skip_nbt_compound(buf: Buffer) -> bytes:
        """
        Пропускает NBT compound тег
        Возвращает сырые байты NBT
        """
        # Простой парсер — пропускаем NBT до TAG_End
        start_pos = buf.pos - 1  # включаем TAG_Compound байт
        depth = 1
        
        while depth > 0 and buf.remaining > 0:
            tag_type = buf.read_ubyte()
            
            if tag_type == 0x00:
                # TAG_End
                depth -= 1
                continue
            
            # Читаем имя тега
            name_length = buf.read_ushort()
            if name_length > 0 and buf.remaining >= name_length:
                buf.read(name_length)  # пропускаем имя
            
            # Пропускаем значение
            Slot._skip_nbt_value(buf, tag_type)
            
            if tag_type == 0x0A:
                depth += 1
        
        return None  # Пока не сохраняем NBT
    
    @staticmethod
    def _skip_nbt_value(buf: Buffer, tag_type: int) -> None:
        """Пропускает значение NBT тега"""
        if buf.remaining <= 0:
            return
        
        try:
            if tag_type == 0x01:    # TAG_Byte
                buf.read(1)
            elif tag_type == 0x02:  # TAG_Short
                buf.read(2)
            elif tag_type == 0x03:  # TAG_Int
                buf.read(4)
            elif tag_type == 0x04:  # TAG_Long
                buf.read(8)
            elif tag_type == 0x05:  # TAG_Float
                buf.read(4)
            elif tag_type == 0x06:  # TAG_Double
                buf.read(8)
            elif tag_type == 0x07:  # TAG_Byte_Array
                length = buf.read_int()
                if length > 0 and buf.remaining >= length:
                    buf.read(length)
            elif tag_type == 0x08:  # TAG_String
                length = buf.read_ushort()
                if length > 0 and buf.remaining >= length:
                    buf.read(length)
            elif tag_type == 0x09:  # TAG_List
                list_type = buf.read_ubyte()
                list_length = buf.read_int()
                for _ in range(max(0, list_length)):
                    if buf.remaining <= 0:
                        break
                    Slot._skip_nbt_value(buf, list_type)
            elif tag_type == 0x0A:  # TAG_Compound
                Slot._skip_nbt_compound(buf)
            elif tag_type == 0x0B:  # TAG_Int_Array
                length = buf.read_int()
                if length > 0 and buf.remaining >= length * 4:
                    buf.read(length * 4)
            elif tag_type == 0x0C:  # TAG_Long_Array
                length = buf.read_int()
                if length > 0 and buf.remaining >= length * 8:
                    buf.read(length * 8)
        except:
            pass  # Если ошибка — просто прекращаем парсинг
    
    def __repr__(self) -> str:
        if self.is_empty:
            return "Slot(empty)"
        return f"Slot({self.item})"