"""
Physics — физический движок Minecraft

Основано на:
- https://www.mcpk.wiki/wiki/Horizontal_Movement_Formulas
- https://minecraft.wiki/w/Entity#Motion_of_entities
- Декомпиляция Minecraft 1.20.4
"""

import math
from typing import TYPE_CHECKING, Optional, Tuple

from .player_state import PlayerState

if TYPE_CHECKING:
    from ..world.world import World


class Physics:
    """
    Физический движок для игрока Minecraft 1.20.4
    
    Константы взяты из декомпилированного кода игры.
    """
    
    # ═══════════════════════════════════════════════════════════
    # КОНСТАНТЫ ФИЗИКИ
    # ═══════════════════════════════════════════════════════════
    
    # Гравитация (блоков/тик²)
    GRAVITY = 0.08
    
    # Сопротивление воздуха (множитель скорости каждый тик)
    DRAG = 0.98
    
    # Трение о землю
    GROUND_FRICTION = 0.6
    SLIPPERINESS_DEFAULT = 0.6
    
    # Скорость ходьбы (базовая)
    WALK_SPEED = 0.1
    
    # Множители скорости
    SPRINT_MULTIPLIER = 1.3
    SNEAK_MULTIPLIER = 0.3
    
    # Прыжок
    JUMP_VELOCITY = 0.42
    JUMP_BOOST_PER_LEVEL = 0.1
    
    # Размеры хитбокса игрока
    PLAYER_WIDTH = 0.6
    PLAYER_HEIGHT = 1.8
    PLAYER_EYE_HEIGHT = 1.62
    
    # Вода
    WATER_DRAG = 0.8
    WATER_GRAVITY = 0.02
    
    # Лава
    LAVA_DRAG = 0.5
    LAVA_GRAVITY = 0.02
    
    def __init__(self, world: "World"):
        self.world = world
    
    # ═══════════════════════════════════════════════════════════
    # ГЛАВНЫЙ МЕТОД — СИМУЛЯЦИЯ ОДНОГО ТИКА
    # ═══════════════════════════════════════════════════════════
    
    def simulate_tick(self, state: PlayerState) -> PlayerState:
        """
        Симулирует один игровой тик (50мс)
        
        Порядок операций как в оригинальном Minecraft:
        1. Применяем управление (WASD)
        2. Прыжок
        3. Применяем гравитацию
        4. Двигаем игрока
        5. Проверяем коллизии
        6. Применяем трение/сопротивление
        """
        # Копируем состояние
        new_state = PlayerState(
            x=state.x, y=state.y, z=state.z,
            vx=state.vx, vy=state.vy, vz=state.vz,
            yaw=state.yaw, pitch=state.pitch,
            on_ground=state.on_ground,
            is_sprinting=state.sprint,
            is_sneaking=state.sneak,
            forward=state.forward,
            strafe=state.strafe,
            jump=state.jump,
            sneak=state.sneak,
            sprint=state.sprint,
            jump_boost=state.jump_boost,
            speed_effect=state.speed_effect,
            slowness=state.slowness,
        )
        
        # Проверяем воду/лаву
        new_state.is_in_water = self._is_in_water(state.x, state.y, state.z)
        new_state.is_in_lava = self._is_in_lava(state.x, state.y, state.z)
        
        # 1. Прыжок
        if state.jump and state.on_ground and not new_state.is_in_water:
            new_state.vy = self._get_jump_velocity(state)
            new_state.on_ground = False
        
        # 2. Горизонтальное движение (WASD)
        self._apply_movement(new_state)
        
        # 3. Гравитация
        if new_state.is_in_water:
            new_state.vy -= self.WATER_GRAVITY
        elif new_state.is_in_lava:
            new_state.vy -= self.LAVA_GRAVITY
        else:
            new_state.vy -= self.GRAVITY
        
        # 4. Ограничение вертикальной скорости
        new_state.vy = max(new_state.vy, -3.92)  # Терминальная скорость
        
        # 5. Движение + коллизии
        self._move_with_collision(new_state)
        
        # 6. Трение и сопротивление воздуха
        self._apply_friction(new_state)
        
        return new_state
    
    # ═══════════════════════════════════════════════════════════
    # ДВИЖЕНИЕ (WASD)
    # ═══════════════════════════════════════════════════════════
    
    def _apply_movement(self, state: PlayerState) -> None:
        """Применяет горизонтальное движение от управления"""
        forward = state.forward
        strafe = state.strafe
        
        # Нормализуем если диагональное движение
        magnitude = math.sqrt(forward * forward + strafe * strafe)
        if magnitude > 1.0:
            forward /= magnitude
            strafe /= magnitude
        
        # Базовая скорость
        speed = self._get_movement_speed(state)
        
        # Множитель в воздухе
        if not state.on_ground:
            speed *= 0.2
        
        # Преобразуем в мировые координаты
        yaw_rad = math.radians(state.yaw)
        sin_yaw = math.sin(yaw_rad)
        cos_yaw = math.cos(yaw_rad)
        
        # Ускорение
        accel_x = (forward * sin_yaw + strafe * cos_yaw) * speed
        accel_z = (forward * cos_yaw - strafe * sin_yaw) * speed
        
        # Применяем ускорение к скорости
        state.vx += accel_x
        state.vz += accel_z
    
    def _get_movement_speed(self, state: PlayerState) -> float:
        """Вычисляет скорость движения с учётом эффектов"""
        speed = self.WALK_SPEED
        
        # Спринт
        if state.sprint and state.forward > 0:
            speed *= self.SPRINT_MULTIPLIER
        
        # Крадучись
        if state.sneak:
            speed *= self.SNEAK_MULTIPLIER
        
        # Эффект скорости
        if state.speed_effect > 0:
            speed *= 1.0 + 0.2 * state.speed_effect
        
        # Эффект замедления
        if state.slowness > 0:
            speed *= max(0.0, 1.0 - 0.15 * state.slowness)
        
        return speed
    
    # ═══════════════════════════════════════════════════════════
    # ПРЫЖОК
    # ═══════════════════════════════════════════════════════════
    
    def _get_jump_velocity(self, state: PlayerState) -> float:
        """Вычисляет начальную скорость прыжка"""
        velocity = self.JUMP_VELOCITY
        
        # Jump Boost эффект
        velocity += state.jump_boost * self.JUMP_BOOST_PER_LEVEL
        
        # Спринт-прыжок даёт буст вперёд
        if state.sprint:
            yaw_rad = math.radians(state.yaw)
            state.vx += math.sin(yaw_rad) * 0.2
            state.vz += math.cos(yaw_rad) * 0.2
        
        return velocity
    
    # ═══════════════════════════════════════════════════════════
    # КОЛЛИЗИИ
    # ═══════════════════════════════════════════════════════════
    
    def _move_with_collision(self, state: PlayerState) -> None:
        """Двигает игрока с проверкой коллизий"""
        # Целевая позиция
        target_x = state.x + state.vx
        target_y = state.y + state.vy
        target_z = state.z + state.vz
        
        # Проверяем вертикальное движение
        if state.vy < 0:
            # Падаем — ищем пол
            floor_y = self._find_floor(state.x, state.y, state.z, state.vy)
            if floor_y is not None and target_y < floor_y:
                target_y = floor_y
                state.vy = 0
                state.on_ground = True
            else:
                state.on_ground = False
        elif state.vy > 0:
            # Прыгаем — проверяем потолок
            ceiling_y = self._find_ceiling(state.x, state.y, state.z)
            if ceiling_y is not None and target_y + self.PLAYER_HEIGHT > ceiling_y:
                target_y = ceiling_y - self.PLAYER_HEIGHT
                state.vy = 0
            state.on_ground = False
        
        # Проверяем горизонтальное движение
        new_x, new_z = self._check_horizontal_collision(
            state.x, target_y, state.z, target_x, target_z
        )
        
        # Если столкнулись — обнуляем скорость
        if abs(new_x - target_x) > 0.001:
            state.vx = 0
        if abs(new_z - target_z) > 0.001:
            state.vz = 0
        
        # Применяем позицию
        state.x = new_x
        state.y = target_y
        state.z = new_z
    
    def _find_floor(self, x: float, y: float, z: float, vy: float) -> Optional[float]:
        """Находит пол под игроком"""
        bx, bz = int(math.floor(x)), int(math.floor(z))
        
        # Проверяем блоки вниз
        check_y = int(math.floor(y + vy))
        
        for by in range(check_y, int(math.floor(y)) + 1):
            block = self.world.get_block(bx, by - 1, bz)
            if block.is_solid:
                return float(by)
        
        return None
    
    def _find_ceiling(self, x: float, y: float, z: float) -> Optional[float]:
        """Находит потолок над игроком"""
        bx, bz = int(math.floor(x)), int(math.floor(z))
        head_y = int(math.floor(y + self.PLAYER_HEIGHT))
        
        block = self.world.get_block(bx, head_y + 1, bz)
        if block.is_solid:
            return float(head_y + 1)
        
        return None
    
    def _check_horizontal_collision(self, x: float, y: float, z: float,
                                      target_x: float, target_z: float) -> Tuple[float, float]:
        """Проверяет горизонтальные коллизии"""
        # Проверяем целевую позицию
        if self._can_stand_at(target_x, y, target_z):
            return target_x, target_z
        
        # Пробуем двигаться только по X
        if self._can_stand_at(target_x, y, z):
            return target_x, z
        
        # Пробуем двигаться только по Z
        if self._can_stand_at(x, y, target_z):
            return x, target_z
        
        # Не можем двигаться
        return x, z
    
    def _can_stand_at(self, x: float, y: float, z: float) -> bool:
        """Проверяет можно ли стоять в позиции"""
        # Хитбокс игрока
        half_width = self.PLAYER_WIDTH / 2
        
        # Проверяем все блоки которые занимает хитбокс
        for bx in range(int(math.floor(x - half_width)), int(math.floor(x + half_width)) + 1):
            for by in range(int(math.floor(y)), int(math.floor(y + self.PLAYER_HEIGHT)) + 1):
                for bz in range(int(math.floor(z - half_width)), int(math.floor(z + half_width)) + 1):
                    block = self.world.get_block(bx, by, bz)
                    if block.is_solid:
                        return False
        
        return True
    
    # ═══════════════════════════════════════════════════════════
    # ТРЕНИЕ
    # ═══════════════════════════════════════════════════════════
    
    def _apply_friction(self, state: PlayerState) -> None:
        """Применяет трение и сопротивление воздуха"""
        if state.is_in_water:
            # В воде
            state.vx *= self.WATER_DRAG
            state.vy *= self.WATER_DRAG
            state.vz *= self.WATER_DRAG
        elif state.is_in_lava:
            # В лаве
            state.vx *= self.LAVA_DRAG
            state.vy *= self.LAVA_DRAG
            state.vz *= self.LAVA_DRAG
        else:
            # Сопротивление воздуха (вертикальное)
            state.vy *= self.DRAG
            
            # Горизонтальное трение
            if state.on_ground:
                # На земле — трение
                friction = self._get_slipperiness(state.x, state.y - 1, state.z)
                factor = friction * 0.91
                state.vx *= factor
                state.vz *= factor
            else:
                # В воздухе
                state.vx *= 0.91
                state.vz *= 0.91
    
    def _get_slipperiness(self, x: float, y: float, z: float) -> float:
        """Получает скользкость блока (лёд = 0.98, обычный = 0.6)"""
        block = self.world.get_block(int(x), int(y), int(z))
        
        # Лёд и упакованный лёд
        # TODO: добавить проверку по типу блока
        
        return self.SLIPPERINESS_DEFAULT
    
    # ═══════════════════════════════════════════════════════════
    # ВСПОМОГАТЕЛЬНЫЕ
    # ═══════════════════════════════════════════════════════════
    
    def _is_in_water(self, x: float, y: float, z: float) -> bool:
        """Проверяет находится ли игрок в воде"""
        block = self.world.get_block(int(x), int(y), int(z))
        return block.is_water
    
    def _is_in_lava(self, x: float, y: float, z: float) -> bool:
        """Проверяет находится ли игрок в лаве"""
        block = self.world.get_block(int(x), int(y), int(z))
        return block.is_lava