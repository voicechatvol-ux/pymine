"""
Path и PathNode — путь и его узлы
"""

from typing import List, Optional, Tuple
import math


class PathNode:
    """
    Узел пути — одна точка маршрута
    """
    
    def __init__(self, x: int, y: int, z: int):
        self.x: int = x
        self.y: int = y
        self.z: int = z
        
        # Для A*
        self.g: float = 0.0  # Стоимость от старта
        self.h: float = 0.0  # Эвристика до цели
        self.f: float = 0.0  # g + h
        
        self.parent: Optional["PathNode"] = None
    
    @property
    def position(self) -> Tuple[int, int, int]:
        return (self.x, self.y, self.z)
    
    def distance_to(self, other: "PathNode") -> float:
        """Расстояние до другого узла"""
        return math.sqrt(
            (self.x - other.x) ** 2 +
            (self.y - other.y) ** 2 +
            (self.z - other.z) ** 2
        )
    
    def __eq__(self, other) -> bool:
        if isinstance(other, PathNode):
            return self.x == other.x and self.y == other.y and self.z == other.z
        return False
    
    def __hash__(self) -> int:
        return hash((self.x, self.y, self.z))
    
    def __repr__(self) -> str:
        return f"PathNode({self.x}, {self.y}, {self.z})"


class Path:
    """
    Путь — последовательность узлов от старта до цели
    """
    
    def __init__(self, nodes: List[PathNode] = None):
        self.nodes: List[PathNode] = nodes or []
        self.current_index: int = 0
    
    @property
    def length(self) -> int:
        """Количество узлов"""
        return len(self.nodes)
    
    @property
    def is_empty(self) -> bool:
        return len(self.nodes) == 0
    
    @property
    def is_finished(self) -> bool:
        """Дошли до конца?"""
        return self.current_index >= len(self.nodes)
    
    @property
    def current_node(self) -> Optional[PathNode]:
        """Текущий узел"""
        if self.current_index < len(self.nodes):
            return self.nodes[self.current_index]
        return None
    
    @property
    def next_node(self) -> Optional[PathNode]:
        """Следующий узел"""
        if self.current_index + 1 < len(self.nodes):
            return self.nodes[self.current_index + 1]
        return None
    
    @property
    def end_node(self) -> Optional[PathNode]:
        """Конечный узел"""
        if self.nodes:
            return self.nodes[-1]
        return None
    
    def advance(self) -> None:
        """Переход к следующему узлу"""
        self.current_index += 1
    
    def reset(self) -> None:
        """Сброс в начало"""
        self.current_index = 0
    
    def total_distance(self) -> float:
        """Общая длина пути"""
        if len(self.nodes) < 2:
            return 0.0
        
        total = 0.0
        for i in range(len(self.nodes) - 1):
            total += self.nodes[i].distance_to(self.nodes[i + 1])
        return total
    
    def __len__(self) -> int:
        return len(self.nodes)
    
    def __iter__(self):
        return iter(self.nodes)
    
    def __repr__(self) -> str:
        if self.is_empty:
            return "Path(empty)"
        return f"Path({len(self.nodes)} nodes, {self.total_distance():.1f} blocks)"