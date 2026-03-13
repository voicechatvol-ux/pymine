"""
Inventory — инвентарь игрока
"""

from typing import Optional, List
from .item import Item, Slot


class Inventory:
    """
    Инвентарь игрока в Minecraft
    
    Структура слотов (window_id = 0, Player Inventory):
        0:      Крафт (результат)
        1-4:    Крафт (сетка 2x2)
        5-8:    Броня (шлем, нагрудник, штаны, ботинки)
        9-35:   Основной инвентарь (3 ряда по 9)
        36-44:  Хотбар (9 слотов)
        45:     Щит (offhand)
    
    Пример:
        # Что в руке?
        item = bot.inventory.held_item
        
        # Все непустые слоты
        for slot_id, slot in bot.inventory.items():
            print(f"Слот {slot_id}: {slot}")
        
        # Броня
        helmet = bot.inventory.helmet
        chestplate = bot.inventory.chestplate
    """
    
    # Константы слотов
    CRAFT_RESULT = 0
    CRAFT_START = 1
    CRAFT_END = 4
    ARMOR_START = 5
    ARMOR_END = 8
    MAIN_START = 9
    MAIN_END = 35
    HOTBAR_START = 36
    HOTBAR_END = 44
    OFFHAND = 45
    
    TOTAL_SLOTS = 46
    
    def __init__(self):
        self.slots: List[Slot] = [Slot() for _ in range(self.TOTAL_SLOTS)]
        self.held_slot_index: int = 0  # 0-8 в хотбаре
    
    # ═══════════════════════════════════════════════════════════
    # ДОСТУП К СЛОТАМ
    # ═══════════════════════════════════════════════════════════
    
    def get_slot(self, index: int) -> Slot:
        """Получает слот по индексу"""
        if 0 <= index < len(self.slots):
            return self.slots[index]
        return Slot()
    
    def set_slot(self, index: int, slot: Slot) -> None:
        """Устанавливает слот"""
        if 0 <= index < len(self.slots):
            self.slots[index] = slot
    
    def set_all_slots(self, slots: List[Slot]) -> None:
        """Устанавливает все слоты"""
        for i, slot in enumerate(slots):
            if i < len(self.slots):
                self.slots[i] = slot
    
    def clear(self) -> None:
        """Очищает инвентарь"""
        self.slots = [Slot() for _ in range(self.TOTAL_SLOTS)]
    
    # ═══════════════════════════════════════════════════════════
    # УДОБНЫЕ СВОЙСТВА
    # ═══════════════════════════════════════════════════════════
    
    @property
    def held_item(self) -> Slot:
        """Предмет в руке"""
        return self.slots[self.HOTBAR_START + self.held_slot_index]
    
    @property
    def offhand(self) -> Slot:
        """Предмет во второй руке"""
        return self.slots[self.OFFHAND]
    
    @property
    def helmet(self) -> Slot:
        """Шлем"""
        return self.slots[5]
    
    @property
    def chestplate(self) -> Slot:
        """Нагрудник"""
        return self.slots[6]
    
    @property
    def leggings(self) -> Slot:
        """Штаны"""
        return self.slots[7]
    
    @property
    def boots(self) -> Slot:
        """Ботинки"""
        return self.slots[8]
    
    @property
    def armor(self) -> List[Slot]:
        """Вся броня [шлем, нагрудник, штаны, ботинки]"""
        return self.slots[5:9]
    
    @property
    def hotbar(self) -> List[Slot]:
        """Хотбар (9 слотов)"""
        return self.slots[self.HOTBAR_START:self.HOTBAR_END + 1]
    
    @property
    def main(self) -> List[Slot]:
        """Основной инвентарь (27 слотов)"""
        return self.slots[self.MAIN_START:self.MAIN_END + 1]
    
    # ═══════════════════════════════════════════════════════════
    # ПОИСК
    # ═══════════════════════════════════════════════════════════
    
    def find_item(self, item_id: int) -> Optional[int]:
        """
        Находит слот с предметом по ID
        
        Возвращает:
            Индекс слота или None
        """
        for i, slot in enumerate(self.slots):
            if not slot.is_empty and slot.item_id == item_id:
                return i
        return None
    
    def find_all_items(self, item_id: int) -> List[int]:
        """Находит все слоты с данным предметом"""
        result = []
        for i, slot in enumerate(self.slots):
            if not slot.is_empty and slot.item_id == item_id:
                result.append(i)
        return result
    
    def count_item(self, item_id: int) -> int:
        """Считает общее количество предмета"""
        total = 0
        for slot in self.slots:
            if not slot.is_empty and slot.item_id == item_id:
                total += slot.count
        return total
    
    def items(self) -> List[tuple]:
        """
        Все непустые слоты
        
        Возвращает:
            Список кортежей (slot_index, slot)
        """
        result = []
        for i, slot in enumerate(self.slots):
            if not slot.is_empty:
                result.append((i, slot))
        return result
    
    @property
    def empty_slots(self) -> int:
        """Количество пустых слотов в основном инвентаре и хотбаре"""
        count = 0
        for i in range(self.MAIN_START, self.HOTBAR_END + 1):
            if self.slots[i].is_empty:
                count += 1
        return count
    
    @property
    def is_full(self) -> bool:
        """Полный ли инвентарь"""
        return self.empty_slots == 0
    
    def __repr__(self) -> str:
        filled = len(self.items())
        return f"Inventory({filled}/{self.TOTAL_SLOTS} filled)"