"""
PlayerState — состояние игрока для физики
"""

import math
from dataclasses import dataclass, field


@dataclass
class PlayerState:
    """Физическое состояние игрока"""
    
    # Позиция
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    
    # Скорость (блоков/тик)
    vx: float = 0.0
    vy: float = 0.0
    vz: float = 0.0
    
    # Поворот
    yaw: float = 0.0
    pitch: float = 0.0
    
    # Состояние
    on_ground: bool = True
    is_sprinting: bool = False
    is_sneaking: bool = False
    is_jumping: bool = False
    is_in_water: bool = False
    is_in_lava: bool = False
    
    # Управление (от -1 до 1)
    forward: float = 0.0  # W/S
    strafe: float = 0.0   # A/D
    jump: bool = False
    sneak: bool = False
    sprint: bool = False
    
    # Эффекты
    jump_boost: int = 0      # Уровень эффекта прыжка
    speed_effect: int = 0    # Уровень эффекта скорости
    slowness: int = 0        # Уровень эффекта замедления
    
    @property
    def position(self) -> tuple:
        return (self.x, self.y, self.z)
    
    @property
    def velocity(self) -> tuple:
        return (self.vx, self.vy, self.vz)
    
    @property
    def horizontal_speed(self) -> float:
        return math.sqrt(self.vx ** 2 + self.vz ** 2)