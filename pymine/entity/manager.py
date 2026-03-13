"""
EntityManager - управление всеми сущностями в мире
"""

import math
from typing import Optional, List, Callable, Dict
from .entity import Entity


class EntityManager:
    """
    Хранит и управляет всеми сущностями
    
    Пример:
        # Ближайший игрок
        player = bot.entities.nearest_player()
        
        # Все мобы в радиусе 10 блоков
        mobs = bot.entities.nearby(10.0, type_filter="hostile")
        
        # Конкретная сущность
        entity = bot.entities.get(entity_id)
    """
    
    def __init__(self):
        self._entities: Dict[int, Entity] = {}
        self._bot_entity_id: int = -1
    
    def set_bot_entity_id(self, entity_id: int) -> None:
        """Устанавливает ID бота (чтобы не включать себя в поиск)"""
        self._bot_entity_id = entity_id
    
    # ═══════════════════════════════════════════════════════════
    # CRUD операции
    # ═══════════════════════════════════════════════════════════
    
    def add(self, entity: Entity) -> None:
        """Добавляет сущность"""
        self._entities[entity.id] = entity
    
    def remove(self, entity_id: int) -> Optional[Entity]:
        """Удаляет сущность, возвращает её если была"""
        return self._entities.pop(entity_id, None)
    
    def remove_many(self, entity_ids: List[int]) -> None:
        """Удаляет несколько сущностей"""
        for eid in entity_ids:
            self._entities.pop(eid, None)
    
    def get(self, entity_id: int) -> Optional[Entity]:
        """Получает сущность по ID"""
        return self._entities.get(entity_id)
    
    def clear(self) -> None:
        """Удаляет все сущности"""
        self._entities.clear()
    
    # ═══════════════════════════════════════════════════════════
    # ПОИСК
    # ═══════════════════════════════════════════════════════════
    
    @property
    def all(self) -> List[Entity]:
        """Все сущности (кроме бота)"""
        return [
            e for e in self._entities.values() 
            if e.id != self._bot_entity_id
        ]
    
    @property
    def count(self) -> int:
        """Количество сущностей"""
        return len(self._entities)
    
    @property
    def players(self) -> List[Entity]:
        """Все игроки"""
        return [e for e in self.all if e.is_player]
    
    @property
    def hostile_mobs(self) -> List[Entity]:
        """Все враждебные мобы"""
        return [e for e in self.all if e.is_hostile]
    
    @property
    def passive_mobs(self) -> List[Entity]:
        """Все мирные мобы"""
        return [e for e in self.all if e.is_passive]
    
    @property
    def items(self) -> List[Entity]:
        """Все предметы на земле"""
        return [e for e in self.all if e.is_item]
    
    def nearby(self, bot_x: float, bot_y: float, bot_z: float,
               radius: float, type_filter: str = None) -> List[Entity]:
        """
        Сущности в радиусе
        
        Аргументы:
            bot_x, bot_y, bot_z: позиция бота
            radius: радиус поиска в блоках
            type_filter: фильтр типа ("player", "hostile", "passive", "item")
        
        Возвращает:
            Список сущностей, отсортированный по расстоянию
        """
        result = []
        
        for entity in self.all:
            dist = entity.distance_to(bot_x, bot_y, bot_z)
            
            if dist > radius:
                continue
            
            # Фильтр по типу
            if type_filter == "player" and not entity.is_player:
                continue
            elif type_filter == "hostile" and not entity.is_hostile:
                continue
            elif type_filter == "passive" and not entity.is_passive:
                continue
            elif type_filter == "item" and not entity.is_item:
                continue
            
            result.append(entity)
        
        # Сортируем по расстоянию
        result.sort(key=lambda e: e.distance_to(bot_x, bot_y, bot_z))
        
        return result
    
    def nearest(self, bot_x: float, bot_y: float, bot_z: float,
                type_filter: str = None, max_distance: float = 100.0) -> Optional[Entity]:
        """
        Ближайшая сущность
        
        Возвращает:
            Entity или None если никого нет
        """
        entities = self.nearby(bot_x, bot_y, bot_z, max_distance, type_filter)
        return entities[0] if entities else None
    
    def find(self, predicate: Callable[[Entity], bool]) -> List[Entity]:
        """
        Поиск по условию
        
        Пример:
            creepers = bot.entities.find(lambda e: e.name == "Creeper")
        """
        return [e for e in self.all if predicate(e)]
    
    def find_one(self, predicate: Callable[[Entity], bool]) -> Optional[Entity]:
        """Находит первую сущность по условию"""
        for e in self.all:
            if predicate(e):
                return e
        return None
    
    def __len__(self) -> int:
        return len(self._entities)
    
    def __contains__(self, entity_id: int) -> bool:
        return entity_id in self._entities
    
    def __repr__(self) -> str:
        return f"EntityManager({len(self._entities)} entities)"