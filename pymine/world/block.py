"""
Block — блоки Minecraft 1.20.4 (Protocol 765)

Данные из: https://pokechu22.github.io/Burger/1.20.4.html
И: https://minecraft-data.prismarine.js.org/?v=1.20.4&d=blocks
"""

# ═══════════════════════════════════════════════════════════════════
# ДИАПАЗОНЫ БЛОКОВ (state_id от-до)
# Формат: (min_state, max_state, name, is_solid, is_passable)
# ═══════════════════════════════════════════════════════════════════

BLOCK_DATA = [
    # Воздух
    (0, 0, "air", False, True),
    
    # Камни
    (1, 1, "stone", True, False),
    (2, 2, "granite", True, False),
    (3, 3, "polished_granite", True, False),
    (4, 4, "diorite", True, False),
    (5, 5, "polished_diorite", True, False),
    (6, 6, "andesite", True, False),
    (7, 7, "polished_andesite", True, False),
    
    # Трава и земля
    (8, 9, "grass_block", True, False),
    (10, 10, "dirt", True, False),
    (11, 11, "coarse_dirt", True, False),
    (12, 13, "podzol", True, False),
    (14, 14, "cobblestone", True, False),
    
    # Доски
    (15, 15, "oak_planks", True, False),
    (16, 16, "spruce_planks", True, False),
    (17, 17, "birch_planks", True, False),
    (18, 18, "jungle_planks", True, False),
    (19, 19, "acacia_planks", True, False),
    (20, 20, "dark_oak_planks", True, False),
    (21, 21, "mangrove_planks", True, False),
    (22, 22, "cherry_planks", True, False),
    (23, 23, "bamboo_planks", True, False),
    (24, 24, "bamboo_mosaic", True, False),
    
    # Саженцы (проходимые!)
    (25, 26, "oak_sapling", False, True),
    (27, 28, "spruce_sapling", False, True),
    (29, 30, "birch_sapling", False, True),
    (31, 32, "jungle_sapling", False, True),
    (33, 34, "acacia_sapling", False, True),
    (35, 36, "cherry_sapling", False, True),
    (37, 38, "dark_oak_sapling", False, True),
    (39, 40, "mangrove_propagule", False, True),
    
    # Бедрок
    (41, 41, "bedrock", True, False),
    
    # Жидкости
    (42, 57, "water", False, True),
    (58, 73, "lava", False, True),
    
    # Песок и гравий
    (74, 74, "sand", True, False),
    (75, 75, "suspicious_sand", True, False),
    (76, 76, "red_sand", True, False),
    (77, 77, "gravel", True, False),
    (78, 78, "suspicious_gravel", True, False),
    
    # Руды
    (79, 79, "gold_ore", True, False),
    (80, 80, "deepslate_gold_ore", True, False),
    (81, 81, "iron_ore", True, False),
    (82, 82, "deepslate_iron_ore", True, False),
    (83, 83, "coal_ore", True, False),
    (84, 84, "deepslate_coal_ore", True, False),
    (85, 85, "nether_gold_ore", True, False),
    
    # Брёвна (имеют состояния по осям)
    (86, 88, "oak_log", True, False),
    (89, 91, "spruce_log", True, False),
    (92, 94, "birch_log", True, False),
    (95, 97, "jungle_log", True, False),
    (98, 100, "acacia_log", True, False),
    (101, 103, "cherry_log", True, False),
    (104, 106, "dark_oak_log", True, False),
    (107, 109, "mangrove_log", True, False),
    (110, 112, "mangrove_roots", True, False),
    (113, 115, "muddy_mangrove_roots", True, False),
    (116, 118, "bamboo_block", True, False),
    (119, 121, "stripped_oak_log", True, False),
    (122, 124, "stripped_spruce_log", True, False),
    (125, 127, "stripped_birch_log", True, False),
    (128, 130, "stripped_jungle_log", True, False),
    (131, 133, "stripped_acacia_log", True, False),
    (134, 136, "stripped_cherry_log", True, False),
    (137, 139, "stripped_dark_oak_log", True, False),
    (140, 142, "stripped_mangrove_log", True, False),
    (143, 145, "stripped_bamboo_block", True, False),
    
    # Древесина (bark)
    (146, 148, "oak_wood", True, False),
    (149, 151, "spruce_wood", True, False),
    (152, 154, "birch_wood", True, False),
    (155, 157, "jungle_wood", True, False),
    (158, 160, "acacia_wood", True, False),
    (161, 163, "cherry_wood", True, False),
    (164, 166, "dark_oak_wood", True, False),
    (167, 169, "mangrove_wood", True, False),
    (170, 172, "stripped_oak_wood", True, False),
    (173, 175, "stripped_spruce_wood", True, False),
    (176, 178, "stripped_birch_wood", True, False),
    (179, 181, "stripped_jungle_wood", True, False),
    (182, 184, "stripped_acacia_wood", True, False),
    (185, 187, "stripped_cherry_wood", True, False),
    (188, 190, "stripped_dark_oak_wood", True, False),
    (191, 193, "stripped_mangrove_wood", True, False),
    
    # Листва (проходимая? Нет, твёрдая но можно стоять на ней)
    (194, 207, "oak_leaves", True, False),
    (208, 221, "spruce_leaves", True, False),
    (222, 235, "birch_leaves", True, False),
    (236, 249, "jungle_leaves", True, False),
    (250, 263, "acacia_leaves", True, False),
    (264, 277, "cherry_leaves", True, False),
    (278, 291, "dark_oak_leaves", True, False),
    (292, 305, "mangrove_leaves", True, False),
    (306, 319, "azalea_leaves", True, False),
    (320, 333, "flowering_azalea_leaves", True, False),
    
    # Губки
    (334, 334, "sponge", True, False),
    (335, 335, "wet_sponge", True, False),
    
    # Стекло
    (336, 336, "glass", True, False),
    
    # Руды продолжение
    (337, 337, "lapis_ore", True, False),
    (338, 338, "deepslate_lapis_ore", True, False),
    (339, 339, "lapis_block", True, False),
    (340, 340, "dispenser", True, False),
    (352, 352, "sandstone", True, False),
    (353, 353, "chiseled_sandstone", True, False),
    (354, 354, "cut_sandstone", True, False),
    
    # Музыкальный блок
    (355, 1154, "note_block", True, False),
    
    # Кровати (полублоки по высоте, но твёрдые)
    (1155, 1218, "bed", True, False),
    
    # Рельсы (проходимые!)
    (1219, 1230, "powered_rail", False, True),
    (1231, 1242, "detector_rail", False, True),
    
    # Поршни
    (1243, 1266, "sticky_piston", True, False),
    
    # Паутина (проходимая, замедляет)
    (1267, 1267, "cobweb", False, True),
    
    # Растительность (ПРОХОДИМАЯ!)
    (1268, 1268, "short_grass", False, True),
    (1269, 1269, "fern", False, True),
    (1270, 1270, "dead_bush", False, True),
    (1271, 1271, "seagrass", False, True),
    (1272, 1273, "tall_seagrass", False, True),
    
    # Поршни продолжение
    (1274, 1297, "piston", True, False),
    (1298, 1321, "piston_head", True, False),
    
    # Шерсть
    (1322, 1322, "white_wool", True, False),
    (1323, 1323, "orange_wool", True, False),
    (1324, 1324, "magenta_wool", True, False),
    (1325, 1325, "light_blue_wool", True, False),
    (1326, 1326, "yellow_wool", True, False),
    (1327, 1327, "lime_wool", True, False),
    (1328, 1328, "pink_wool", True, False),
    (1329, 1329, "gray_wool", True, False),
    (1330, 1330, "light_gray_wool", True, False),
    (1331, 1331, "cyan_wool", True, False),
    (1332, 1332, "purple_wool", True, False),
    (1333, 1333, "blue_wool", True, False),
    (1334, 1334, "brown_wool", True, False),
    (1335, 1335, "green_wool", True, False),
    (1336, 1336, "red_wool", True, False),
    (1337, 1337, "black_wool", True, False),
    
    # Движущийся поршень
    (1338, 1349, "moving_piston", True, False),
    
    # Цветы (ПРОХОДИМЫЕ!)
    (1350, 1350, "dandelion", False, True),
    (1351, 1351, "torchflower", False, True),
    (1352, 1352, "poppy", False, True),
    (1353, 1353, "blue_orchid", False, True),
    (1354, 1354, "allium", False, True),
    (1355, 1355, "azure_bluet", False, True),
    (1356, 1356, "red_tulip", False, True),
    (1357, 1357, "orange_tulip", False, True),
    (1358, 1358, "white_tulip", False, True),
    (1359, 1359, "pink_tulip", False, True),
    (1360, 1360, "oxeye_daisy", False, True),
    (1361, 1361, "cornflower", False, True),
    (1362, 1362, "wither_rose", False, True),
    (1363, 1363, "lily_of_the_valley", False, True),
    
    # Грибы (проходимые)
    (1364, 1364, "brown_mushroom", False, True),
    (1365, 1365, "red_mushroom", False, True),
    
    # Блоки металлов
    (1366, 1366, "gold_block", True, False),
    (1367, 1367, "iron_block", True, False),
    
    # Плиты
    (1368, 1373, "oak_slab", True, False),
    (1374, 1379, "spruce_slab", True, False),
    (1380, 1385, "birch_slab", True, False),
    (1386, 1391, "jungle_slab", True, False),
    (1392, 1397, "acacia_slab", True, False),
    (1398, 1403, "cherry_slab", True, False),
    (1404, 1409, "dark_oak_slab", True, False),
    (1410, 1415, "mangrove_slab", True, False),
    (1416, 1421, "bamboo_slab", True, False),
    (1422, 1427, "bamboo_mosaic_slab", True, False),
    (1428, 1433, "stone_slab", True, False),
    (1434, 1439, "smooth_stone_slab", True, False),
    (1440, 1445, "sandstone_slab", True, False),
    (1446, 1451, "cut_sandstone_slab", True, False),
    (1452, 1457, "petrified_oak_slab", True, False),
    (1458, 1463, "cobblestone_slab", True, False),
    (1464, 1469, "brick_slab", True, False),
    (1470, 1475, "stone_brick_slab", True, False),
    (1476, 1481, "mud_brick_slab", True, False),
    (1482, 1487, "nether_brick_slab", True, False),
    (1488, 1493, "quartz_slab", True, False),
    (1494, 1499, "red_sandstone_slab", True, False),
    (1500, 1505, "cut_red_sandstone_slab", True, False),
    (1506, 1511, "purpur_slab", True, False),
    
    # Кирпичи
    (1512, 1512, "bricks", True, False),
    
    # TNT
    (1513, 1514, "tnt", True, False),
    
    # Книжная полка
    (1515, 1515, "bookshelf", True, False),
    
    # Замшелый булыжник и обсидиан
    (1516, 1516, "mossy_cobblestone", True, False),
    (1517, 1517, "obsidian", True, False),
    
    # Факелы (ПРОХОДИМЫЕ!)
    (1518, 1518, "torch", False, True),
    (1519, 1522, "wall_torch", False, True),
    
    # Огонь (проходимый, опасный)
    (1523, 2034, "fire", False, True),
    
    # Огонь душ
    (2035, 2035, "soul_fire", False, True),
    
    # Спавнер
    (2036, 2036, "spawner", True, False),
    
    # Лестницы (ступеньки)
    (2037, 2116, "oak_stairs", True, False),
    
    # Сундуки
    (2117, 2140, "chest", True, False),
    
    # Редстоун провод (проходимый!)
    (2141, 3436, "redstone_wire", False, True),
    
    # Руды
    (3437, 3437, "diamond_ore", True, False),
    (3438, 3438, "deepslate_diamond_ore", True, False),
    (3439, 3439, "diamond_block", True, False),
    
    # Верстак
    (3440, 3440, "crafting_table", True, False),
    
    # Пшеница (проходимая!)
    (3441, 3448, "wheat", False, True),
    
    # Земля
    (3449, 3449, "farmland", True, False),
    
    # Печь
    (3450, 3457, "furnace", True, False),
    
    # Знаки (проходимые!)
    (3458, 3489, "oak_sign", False, True),
    (3490, 3521, "spruce_sign", False, True),
    (3522, 3553, "birch_sign", False, True),
    (3554, 3585, "jungle_sign", False, True),
    (3586, 3617, "acacia_sign", False, True),
    (3618, 3649, "cherry_sign", False, True),
    (3650, 3681, "dark_oak_sign", False, True),
    (3682, 3713, "mangrove_sign", False, True),
    (3714, 3745, "bamboo_sign", False, True),
    
    # Двери
    (3746, 3809, "oak_door", True, False),
    
    # Лестницы (приставные, можно карабкаться!)
    (3810, 3817, "ladder", False, True),
    
    # Рельсы (проходимые!)
    (3818, 3827, "rail", False, True),
    
    # Лестницы продолжение
    (3828, 3907, "cobblestone_stairs", True, False),
    
    # Настенные знаки (проходимые!)
    (3908, 3915, "oak_wall_sign", False, True),
    (3916, 3923, "spruce_wall_sign", False, True),
    (3924, 3931, "birch_wall_sign", False, True),
    (3932, 3939, "jungle_wall_sign", False, True),
    (3940, 3947, "acacia_wall_sign", False, True),
    (3948, 3955, "cherry_wall_sign", False, True),
    (3956, 3963, "dark_oak_wall_sign", False, True),
    (3964, 3971, "mangrove_wall_sign", False, True),
    (3972, 3979, "bamboo_wall_sign", False, True),
    
    # Висячие знаки
    (3980, 4107, "oak_hanging_sign", False, True),
    
    # Рычаги (проходимые!)
    (4236, 4259, "lever", False, True),
    
    # Нажимные плиты (проходимые!)
    (4260, 4261, "stone_pressure_plate", False, True),
    
    # Железные двери
    (4262, 4325, "iron_door", True, False),
    
    # Деревянные нажимные плиты (проходимые!)
    (4326, 4327, "oak_pressure_plate", False, True),
    (4328, 4329, "spruce_pressure_plate", False, True),
    (4330, 4331, "birch_pressure_plate", False, True),
    (4332, 4333, "jungle_pressure_plate", False, True),
    (4334, 4335, "acacia_pressure_plate", False, True),
    (4336, 4337, "cherry_pressure_plate", False, True),
    (4338, 4339, "dark_oak_pressure_plate", False, True),
    (4340, 4341, "mangrove_pressure_plate", False, True),
    (4342, 4343, "bamboo_pressure_plate", False, True),
    
    # Редстоун руда
    (4344, 4344, "redstone_ore", True, False),
    (4345, 4345, "deepslate_redstone_ore", True, False),
    (4346, 4346, "redstone_ore_lit", True, False),
    (4347, 4347, "deepslate_redstone_ore_lit", True, False),
    
    # Редстоун факелы (проходимые!)
    (4348, 4349, "redstone_torch", False, True),
    (4350, 4357, "redstone_wall_torch", False, True),
    
    # Кнопки (проходимые!)
    (4358, 4381, "stone_button", False, True),
    
    # Снег (слои)
    (4382, 4389, "snow", False, True),  # Тонкий снег проходим
    
    # Лёд
    (4390, 4390, "ice", True, False),
    
    # Снежный блок
    (4391, 4391, "snow_block", True, False),
    
    # Кактус (опасный, но твёрдый)
    (4392, 4407, "cactus", True, False),
    
    # Глина
    (4408, 4408, "clay", True, False),
    
    # Сахарный тростник (проходимый!)
    (4409, 4424, "sugar_cane", False, True),
    
    # Тыквы
    (4441, 4441, "pumpkin", True, False),
    
    # Незеррак
    (4442, 4442, "netherrack", True, False),
    
    # Песок душ
    (4443, 4443, "soul_sand", True, False),
    
    # Земля душ  
    (4444, 4444, "soul_soil", True, False),
    
    # Базальт
    (4445, 4447, "basalt", True, False),
    (4448, 4450, "polished_basalt", True, False),
    
    # Факел душ (проходимый!)
    (4451, 4451, "soul_torch", False, True),
    (4452, 4455, "soul_wall_torch", False, True),
    
    # Светокамень
    (4456, 4456, "glowstone", True, False),
    
    # Портал (проходимый!)
    (4457, 4458, "nether_portal", False, True),
    
    # Тыквы
    (4459, 4462, "carved_pumpkin", True, False),
    (4463, 4466, "jack_o_lantern", True, False),
    
    # Торты
    (4467, 4473, "cake", True, False),
    
    # Высокая трава и высокие цветы (ПРОХОДИМЫЕ!)
    (10122, 10125, "sunflower", False, True),
    (10126, 10129, "lilac", False, True),
    (10130, 10133, "rose_bush", False, True),
    (10134, 10137, "peony", False, True),
    (10138, 10141, "tall_grass", False, True),
    (10142, 10145, "large_fern", False, True),
    
    # Баннеры
    (10174, 10429, "banner", True, False),
    
    # Ковры (проходимые, но можно стоять)
    (10526, 10541, "carpet", False, True),
    
    # Терракота
    (10542, 10542, "terracotta", True, False),
    (10543, 10558, "colored_terracotta", True, False),
    
    # Структурный блок
    (18944, 18955, "structure_block", True, False),
    
    # Воздух пещер и пустоты
    (12958, 12958, "cave_air", False, True),
    (12959, 12959, "void_air", False, True),
    
    # Пузырьковая колонна
    (12960, 12961, "bubble_column", False, True),
    
    # Сладкие ягоды (проходимые!)
    (18593, 18596, "sweet_berry_bush", False, True),
    
    # Бамбук (проходимый!)
    (12756, 12767, "bamboo", False, True),
    
    # Лианы (проходимые, можно карабкаться!)
    (6810, 6841, "vine", False, True),
    
    # Кувшинка (проходимая!)
    (6842, 6842, "lily_pad", False, True),
]


# Создаём быстрый lookup
_BLOCK_LOOKUP = {}
_SOLID_SET = set()
_PASSABLE_SET = set()

for min_state, max_state, name, is_solid, is_passable in BLOCK_DATA:
    for state_id in range(min_state, max_state + 1):
        _BLOCK_LOOKUP[state_id] = name
        if is_solid:
            _SOLID_SET.add(state_id)
        if is_passable:
            _PASSABLE_SET.add(state_id)


def get_block_name(state_id: int) -> str:
    """Получает название блока"""
    return _BLOCK_LOOKUP.get(state_id, f"unknown_{state_id}")


class Block:
    """Блок в мире Minecraft"""
    
    __slots__ = ('state_id',)
    
    def __init__(self, state_id: int = 0):
        self.state_id = state_id
    
    @property
    def name(self) -> str:
        return get_block_name(self.state_id)
    
    @property
    def is_air(self) -> bool:
        return self.state_id == 0 or self.state_id == 12958 or self.state_id == 12959
    
    @property
    def is_solid(self) -> bool:
        """Твёрдый блок (нельзя пройти сквозь)"""
        # Если в списке твёрдых — да
        if self.state_id in _SOLID_SET:
            return True
        # Если в списке проходимых — нет
        if self.state_id in _PASSABLE_SET:
            return False
        # Неизвестный блок — считаем твёрдым (безопаснее)
        if self.state_id not in _BLOCK_LOOKUP:
            return True
        return False
    
    @property
    def is_passable(self) -> bool:
        """Можно пройти сквозь"""
        return not self.is_solid
    
    @property
    def is_water(self) -> bool:
        return 42 <= self.state_id <= 57
    
    @property
    def is_lava(self) -> bool:
        return 58 <= self.state_id <= 73
    
    @property
    def is_liquid(self) -> bool:
        return self.is_water or self.is_lava
    
    @property
    def is_climbable(self) -> bool:
        """Можно карабкаться (лестницы, лианы)"""
        name = self.name
        return name in ("ladder", "vine")
    
    @property
    def is_dangerous(self) -> bool:
        """Опасный блок"""
        if self.is_lava:
            return True
        name = self.name
        return name in ("cactus", "wither_rose", "fire", "soul_fire", "magma_block")
    
    def __repr__(self) -> str:
        return f"Block({self.name})"
    
    def __eq__(self, other) -> bool:
        if isinstance(other, Block):
            return self.state_id == other.state_id
        if isinstance(other, int):
            return self.state_id == other
        return False
    
    def __hash__(self) -> int:
        return self.state_id