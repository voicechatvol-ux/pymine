"""
Entity - класс сущности в мире Minecraft
"""

import math
import time


# Типы сущностей в Minecraft 1.20.4
# Полный список: https://wiki.vg/Entity_metadata#Entities
ENTITY_TYPES = {
    0: "Allay",
    1: "Area Effect Cloud",
    2: "Armor Stand",
    3: "Arrow",
    4: "Axolotl",
    5: "Bat",
    6: "Bee",
    7: "Blaze",
    8: "Block Display",
    9: "Boat",
    10: "Breeze",
    11: "Camel",
    12: "Cat",
    13: "Cave Spider",
    14: "Chest Boat",
    15: "Chest Minecart",
    16: "Chicken",
    17: "Cod",
    18: "Command Block Minecart",
    19: "Cow",
    20: "Creeper",
    21: "Dolphin",
    22: "Donkey",
    23: "Dragon Fireball",
    24: "Drowned",
    25: "Egg",
    26: "Elder Guardian",
    27: "End Crystal",
    28: "Ender Dragon",
    29: "Ender Pearl",
    30: "Enderman",
    31: "Endermite",
    32: "Evoker",
    33: "Evoker Fangs",
    34: "Experience Bottle",
    35: "Experience Orb",
    36: "Eye of Ender",
    37: "Falling Block",
    38: "Firework Rocket",
    39: "Fox",
    40: "Frog",
    41: "Furnace Minecart",
    42: "Ghast",
    43: "Giant",
    44: "Glow Item Frame",
    45: "Glow Squid",
    46: "Goat",
    47: "Guardian",
    48: "Hoglin",
    49: "Hopper Minecart",
    50: "Horse",
    51: "Husk",
    52: "Illusioner",
    53: "Interaction",
    54: "Iron Golem",
    55: "Item",
    56: "Item Display",
    57: "Item Frame",
    58: "Fireball",
    59: "Leash Knot",
    60: "Lightning Bolt",
    61: "Llama",
    62: "Llama Spit",
    63: "Magma Cube",
    64: "Marker",
    65: "Minecart",
    66: "Mooshroom",
    67: "Mule",
    68: "Ocelot",
    69: "Painting",
    70: "Panda",
    71: "Parrot",
    72: "Phantom",
    73: "Pig",
    74: "Piglin",
    75: "Piglin Brute",
    76: "Pillager",
    77: "Polar Bear",
    78: "Potion",
    79: "Pufferfish",
    80: "Rabbit",
    81: "Ravager",
    82: "Salmon",
    83: "Sheep",
    84: "Shulker",
    85: "Shulker Bullet",
    86: "Silverfish",
    87: "Skeleton",
    88: "Skeleton Horse",
    89: "Slime",
    90: "Small Fireball",
    91: "Sniffer",
    92: "Snow Golem",
    93: "Snowball",
    94: "Spawner Minecart",
    95: "Spectral Arrow",
    96: "Spider",
    97: "Squid",
    98: "Stray",
    99: "Strider",
    100: "Tadpole",
    101: "Text Display",
    102: "TNT",
    103: "TNT Minecart",
    104: "Trader Llama",
    105: "Trident",
    106: "Tropical Fish",
    107: "Turtle",
    108: "Vex",
    109: "Villager",
    110: "Vindicator",
    111: "Wandering Trader",
    112: "Warden",
    113: "Wind Charge",
    114: "Witch",
    115: "Wither",
    116: "Wither Skeleton",
    117: "Wither Skull",
    118: "Wolf",
    119: "Zoglin",
    120: "Zombie",
    121: "Zombie Horse",
    122: "Zombie Villager",
    123: "Zombified Piglin",
    124: "Player",
    125: "Fishing Bobber",
}

# Враждебные мобы
HOSTILE_MOBS = {
    7, 13, 20, 24, 28, 30, 32, 42, 48, 51, 52,
    63, 72, 74, 75, 76, 81, 84, 86, 87, 89, 96,
    98, 108, 110, 112, 114, 115, 116, 119, 120, 122, 123
}

# Мирные мобы
PASSIVE_MOBS = {
    4, 5, 11, 12, 16, 17, 19, 21, 22, 39, 40,
    46, 50, 61, 66, 67, 68, 70, 71, 73, 77, 79,
    80, 82, 83, 91, 92, 97, 99, 100, 104, 106, 107,
    109, 111, 118
}


class Entity:
    """
    Представляет сущность в мире Minecraft
    """
    
    def __init__(self, entity_id: int, uuid: bytes, entity_type: int,
                 x: float, y: float, z: float):
        # Идентификаторы
        self.id: int = entity_id
        self.uuid: bytes = uuid
        self.type_id: int = entity_type
        
        # Позиция
        self.x: float = x
        self.y: float = y
        self.z: float = z
        
        # Поворот
        self.yaw: float = 0.0
        self.pitch: float = 0.0
        self.head_yaw: float = 0.0
        
        # Скорость
        self.velocity_x: float = 0.0
        self.velocity_y: float = 0.0
        self.velocity_z: float = 0.0
        
        # Состояние
        self.on_ground: bool = True
        
        # Время последнего обновления
        self.last_update: float = time.time()
    
    @property
    def name(self) -> str:
        """Название типа сущности"""
        return ENTITY_TYPES.get(self.type_id, f"Unknown({self.type_id})")
    
    @property
    def position(self) -> tuple:
        """Позиция (x, y, z)"""
        return (self.x, self.y, self.z)
    
    @property
    def is_hostile(self) -> bool:
        """Враждебный ли моб"""
        return self.type_id in HOSTILE_MOBS
    
    @property
    def is_passive(self) -> bool:
        """Мирный ли моб"""
        return self.type_id in PASSIVE_MOBS
    
    @property
    def is_player(self) -> bool:
        """Игрок ли это"""
        return self.type_id == 124
    
    @property
    def is_item(self) -> bool:
        """Предмет на земле"""
        return self.type_id == 55
    
    @property
    def is_xp_orb(self) -> bool:
        """Шар опыта"""
        return self.type_id == 35
    
    def distance_to(self, x: float, y: float, z: float) -> float:
        """Расстояние до точки"""
        return math.sqrt(
            (self.x - x) ** 2 +
            (self.y - y) ** 2 +
            (self.z - z) ** 2
        )
    
    def distance_to_entity(self, other: "Entity") -> float:
        """Расстояние до другой сущности"""
        return self.distance_to(other.x, other.y, other.z)
    
    def update_position(self, x: float, y: float, z: float) -> None:
        """Обновляет позицию"""
        self.x = x
        self.y = y
        self.z = z
        self.last_update = time.time()
    
    def apply_delta(self, dx: float, dy: float, dz: float) -> None:
        """Применяет дельту позиции"""
        self.x += dx
        self.y += dy
        self.z += dz
        self.last_update = time.time()
    
    def __repr__(self) -> str:
        return f"Entity(id={self.id}, type={self.name}, pos=({self.x:.1f}, {self.y:.1f}, {self.z:.1f}))"