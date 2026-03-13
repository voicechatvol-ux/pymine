"""
Pathfinder — A* с оптимизацией
"""

import math
import heapq
from typing import List, Optional, Set, Tuple, TYPE_CHECKING

from .path import Path, PathNode

if TYPE_CHECKING:
    from ..world.world import World


class Pathfinder:
    """Поиск пути A*"""
    
    # 8 направлений (включая диагонали)
    MOVES = [
        (1, 0),    # восток
        (-1, 0),   # запад
        (0, 1),    # юг
        (0, -1),   # север
        (1, 1),    # ЮВ
        (1, -1),   # СВ
        (-1, 1),   # ЮЗ
        (-1, -1),  # СЗ
    ]
    
    def __init__(self, world: "World"):
        self.world = world
        self.max_iterations = 2000
        self.max_fall = 3
        self.max_jump = 1
    
    def find_path(self, sx: float, sy: float, sz: float,
                  gx: float, gy: float, gz: float) -> Optional[Path]:
        """Находит путь"""
        
        start_x, start_z = int(math.floor(sx)), int(math.floor(sz))
        goal_x, goal_z = int(math.floor(gx)), int(math.floor(gz))
        start_y = self._find_ground(start_x, int(sy), start_z)
        goal_y = self._find_ground(goal_x, int(gy), goal_z)
        
        if start_y is None:
            start_y = int(sy)
        if goal_y is None:
            goal_y = int(gy)
        
        start = PathNode(start_x, start_y, start_z)
        goal = PathNode(goal_x, goal_y, goal_z)
        
        # Уже на месте?
        if abs(start_x - goal_x) <= 1 and abs(start_z - goal_z) <= 1:
            return Path([start, goal])
        
        # A*
        open_set = []
        closed = set()
        g_score = {}
        
        start.g = 0
        start.h = self._heuristic(start, goal)
        start.f = start.h
        g_score[(start.x, start.y, start.z)] = 0
        
        counter = 0
        heapq.heappush(open_set, (start.f, counter, start))
        
        for iteration in range(self.max_iterations):
            if not open_set:
                break
            
            _, _, current = heapq.heappop(open_set)
            key = (current.x, current.y, current.z)
            
            if key in closed:
                continue
            closed.add(key)
            
            # Достигли?
            dist = abs(current.x - goal.x) + abs(current.z - goal.z)
            if dist <= 1:
                path = self._build_path(current)
                return self._smooth_path(path)
            
            # Соседи
            for dx, dz in self.MOVES:
                nx, nz = current.x + dx, current.z + dz
                
                # Диагональ — проверяем что не срезаем угол
                if dx != 0 and dz != 0:
                    if not self._passable(current.x + dx, current.y, current.z):
                        continue
                    if not self._passable(current.x, current.y, current.z + dz):
                        continue
                
                for ny in self._get_valid_y(nx, current.y, nz):
                    nkey = (nx, ny, nz)
                    if nkey in closed:
                        continue
                    
                    # Стоимость
                    base_cost = 1.414 if (dx != 0 and dz != 0) else 1.0
                    if ny > current.y:
                        base_cost += 0.5  # Прыжок
                    elif ny < current.y:
                        base_cost += 0.2  # Падение
                    
                    new_g = g_score[key] + base_cost
                    
                    if nkey not in g_score or new_g < g_score[nkey]:
                        g_score[nkey] = new_g
                        
                        node = PathNode(nx, ny, nz)
                        node.g = new_g
                        node.h = self._heuristic(node, goal)
                        node.f = node.g + node.h
                        node.parent = current
                        
                        counter += 1
                        heapq.heappush(open_set, (node.f, counter, node))
        
        return None
    
    def _heuristic(self, a: PathNode, b: PathNode) -> float:
        """Эвристика — расстояние"""
        dx = abs(a.x - b.x)
        dz = abs(a.z - b.z)
        # Октильное расстояние (для 8 направлений)
        return max(dx, dz) + 0.414 * min(dx, dz)
    
    def _get_valid_y(self, x: int, current_y: int, z: int) -> List[int]:
        """Возможные Y"""
        result = []
        
        # Тот же уровень
        if self._standable(x, current_y, z):
            result.append(current_y)
            return result  # Если можем идти прямо — не прыгаем/падаем
        
        # Прыжок
        if self._standable(x, current_y + 1, z):
            # Проверяем что можем подпрыгнуть (2 блока над головой)
            if self._passable(x, current_y + 2, z):
                result.append(current_y + 1)
        
        # Падение
        for fall in range(1, self.max_fall + 1):
            if self._standable(x, current_y - fall, z):
                result.append(current_y - fall)
                break
        
        return result
    
    def _standable(self, x: int, y: int, z: int) -> bool:
        """Можно ли стоять"""
        ground = self.world.get_block(x, y - 1, z)
        feet = self.world.get_block(x, y, z)
        head = self.world.get_block(x, y + 1, z)
        
        return ground.is_solid and not feet.is_solid and not head.is_solid
    
    def _passable(self, x: int, y: int, z: int) -> bool:
        """Проходим ли блок"""
        block = self.world.get_block(x, y, z)
        return not block.is_solid
    
    def _find_ground(self, x: int, y: int, z: int) -> Optional[int]:
        """Находит Y земли"""
        for check_y in range(y + 3, y - 10, -1):
            if self._standable(x, check_y, z):
                return check_y
        return None
    
    def _build_path(self, end: PathNode) -> Path:
        """Строит путь"""
        nodes = []
        current = end
        while current:
            nodes.append(current)
            current = current.parent
        nodes.reverse()
        return Path(nodes)
    
    def _smooth_path(self, path: Path) -> Path:
        """
        Упрощает путь — убирает лишние точки
        Если можно идти напрямую от A к C — убираем B
        """
        if path.length <= 2:
            return path
        
        smoothed = [path.nodes[0]]
        i = 0
        
        while i < len(path.nodes) - 1:
            current = path.nodes[i]
            
            # Ищем самую дальнюю точку до которой можно идти напрямую
            best_j = i + 1
            
            for j in range(i + 2, len(path.nodes)):
                target = path.nodes[j]
                
                # Проверяем можно ли идти напрямую
                if self._can_walk_direct(current, target):
                    best_j = j
            
            smoothed.append(path.nodes[best_j])
            i = best_j
        
        return Path(smoothed)
    
    def _can_walk_direct(self, a: PathNode, b: PathNode) -> bool:
        """Можно ли идти напрямую между двумя точками"""
        # Если большая разница высот — нельзя
        if abs(a.y - b.y) > 1:
            return False
        
        # Проверяем все блоки на пути
        dx = b.x - a.x
        dz = b.z - a.z
        steps = max(abs(dx), abs(dz))
        
        if steps == 0:
            return True
        
        for i in range(1, steps):
            t = i / steps
            x = int(a.x + dx * t)
            z = int(a.z + dz * t)
            y = a.y
            
            if not self._standable(x, y, z):
                # Пробуем на 1 выше/ниже
                if not self._standable(x, y + 1, z) and not self._standable(x, y - 1, z):
                    return False
        
        return True