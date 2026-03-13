"""
Реестр пакетов Minecraft 1.20.4 (Protocol 765)

Источник: https://wiki.vg/Protocol
"""


class PacketRegistry:
    """
    Содержит ID всех пакетов для версии 1.20.4
    
    CB = Clientbound (сервер -> клиент)
    SB = Serverbound (клиент -> сервер)
    """
    
    # ═══════════════════════════════════════════════════════════
    # PLAY STATE - CLIENTBOUND (сервер отправляет нам)
    # ═══════════════════════════════════════════════════════════
    
    class Play:
        class Clientbound:
            BUNDLE_DELIMITER = 0x00
            SPAWN_ENTITY = 0x01
            SPAWN_EXPERIENCE_ORB = 0x02
            ENTITY_ANIMATION = 0x03
            AWARD_STATISTICS = 0x04
            ACKNOWLEDGE_BLOCK_CHANGE = 0x05
            SET_BLOCK_DESTROY_STAGE = 0x06
            BLOCK_ENTITY_DATA = 0x07
            BLOCK_ACTION = 0x08
            BLOCK_UPDATE = 0x09
            BOSS_BAR = 0x0A
            CHANGE_DIFFICULTY = 0x0B
            CHUNK_BATCH_FINISHED = 0x0C
            CHUNK_BATCH_START = 0x0D
            CHUNK_BIOMES = 0x0E
            CLEAR_TITLES = 0x0F
            COMMAND_SUGGESTIONS_RESPONSE = 0x10
            COMMANDS = 0x11
            CLOSE_CONTAINER = 0x12
            SET_CONTAINER_CONTENT = 0x13
            SET_CONTAINER_PROPERTY = 0x14
            SET_CONTAINER_SLOT = 0x15
            SET_COOLDOWN = 0x16
            CHAT_SUGGESTIONS = 0x17
            PLUGIN_MESSAGE = 0x18
            DAMAGE_EVENT = 0x19
            DELETE_MESSAGE = 0x1A
            DISCONNECT = 0x1B
            DISGUISED_CHAT_MESSAGE = 0x1C
            ENTITY_EVENT = 0x1D
            EXPLOSION = 0x1E
            UNLOAD_CHUNK = 0x1F
            GAME_EVENT = 0x20
            OPEN_HORSE_SCREEN = 0x21
            HURT_ANIMATION = 0x22
            INITIALIZE_WORLD_BORDER = 0x23
            KEEP_ALIVE = 0x24
            CHUNK_DATA_AND_UPDATE_LIGHT = 0x25
            WORLD_EVENT = 0x26
            PARTICLE = 0x27
            UPDATE_LIGHT = 0x28
            LOGIN = 0x29
            MAP_DATA = 0x2A
            MERCHANT_OFFERS = 0x2B
            UPDATE_ENTITY_POSITION = 0x2C
            UPDATE_ENTITY_POSITION_AND_ROTATION = 0x2D
            UPDATE_ENTITY_ROTATION = 0x2E
            MOVE_VEHICLE = 0x2F
            OPEN_BOOK = 0x30
            OPEN_SCREEN = 0x31
            OPEN_SIGN_EDITOR = 0x32
            PING = 0x33
            PING_RESPONSE = 0x34
            PLACE_GHOST_RECIPE = 0x35
            PLAYER_ABILITIES = 0x36
            PLAYER_CHAT_MESSAGE = 0x37
            END_COMBAT = 0x38
            ENTER_COMBAT = 0x39
            COMBAT_DEATH = 0x3A
            PLAYER_INFO_REMOVE = 0x3B
            PLAYER_INFO_UPDATE = 0x3C
            LOOK_AT = 0x3D
            SYNCHRONIZE_PLAYER_POSITION = 0x3E
            UPDATE_RECIPE_BOOK = 0x3F
            REMOVE_ENTITIES = 0x40
            REMOVE_ENTITY_EFFECT = 0x41
            RESET_SCORE = 0x42
            REMOVE_RESOURCE_PACK = 0x43
            ADD_RESOURCE_PACK = 0x44
            RESPAWN = 0x45
            SET_HEAD_ROTATION = 0x46
            UPDATE_SECTION_BLOCKS = 0x47
            SELECT_ADVANCEMENTS_TAB = 0x48
            SERVER_DATA = 0x49
            SET_ACTION_BAR_TEXT = 0x4A
            SET_BORDER_CENTER = 0x4B
            SET_BORDER_LERP_SIZE = 0x4C
            SET_BORDER_SIZE = 0x4D
            SET_BORDER_WARNING_DELAY = 0x4E
            SET_BORDER_WARNING_DISTANCE = 0x4F
            SET_CAMERA = 0x50
            SET_HELD_ITEM = 0x51
            SET_CENTER_CHUNK = 0x52
            SET_RENDER_DISTANCE = 0x53
            SET_DEFAULT_SPAWN_POSITION = 0x54
            DISPLAY_OBJECTIVE = 0x55
            SET_ENTITY_METADATA = 0x56
            LINK_ENTITIES = 0x57
            SET_ENTITY_VELOCITY = 0x58
            SET_EQUIPMENT = 0x59
            SET_EXPERIENCE = 0x5A
            SET_HEALTH = 0x5B
            UPDATE_OBJECTIVES = 0x5C
            SET_PASSENGERS = 0x5D
            UPDATE_TEAMS = 0x5E
            UPDATE_SCORE = 0x5F
            SET_SIMULATION_DISTANCE = 0x60
            SET_SUBTITLE_TEXT = 0x61
            UPDATE_TIME = 0x62
            SET_TITLE_TEXT = 0x63
            SET_TITLE_ANIMATION_TIMES = 0x64
            ENTITY_SOUND_EFFECT = 0x65
            SOUND_EFFECT = 0x66
            START_CONFIGURATION = 0x67
            STOP_SOUND = 0x68
            SYSTEM_CHAT_MESSAGE = 0x69
            SET_TAB_LIST_HEADER_AND_FOOTER = 0x6A
            TAG_QUERY_RESPONSE = 0x6B
            PICKUP_ITEM = 0x6C
            TELEPORT_ENTITY = 0x6D
            SET_TICKING_STATE = 0x6E
            STEP_TICK = 0x6F
            UPDATE_ADVANCEMENTS = 0x70
            UPDATE_ATTRIBUTES = 0x71
            ENTITY_EFFECT = 0x72
            UPDATE_RECIPES = 0x73
            UPDATE_TAGS = 0x74
        
        # ═══════════════════════════════════════════════════════════
        # PLAY STATE - SERVERBOUND (мы отправляем серверу)
        # ═══════════════════════════════════════════════════════════
        
        class Serverbound:
            CONFIRM_TELEPORTATION = 0x00
            QUERY_BLOCK_ENTITY_TAG = 0x01
            CHANGE_DIFFICULTY = 0x02
            ACKNOWLEDGE_MESSAGE = 0x03
            CHAT_COMMAND = 0x04
            CHAT_MESSAGE = 0x05
            PLAYER_SESSION = 0x06
            CHUNK_BATCH_RECEIVED = 0x07
            CLIENT_STATUS = 0x08  # Respawn
            CLIENT_INFORMATION = 0x09
            COMMAND_SUGGESTIONS_REQUEST = 0x0A
            ACKNOWLEDGE_CONFIGURATION = 0x0B
            CLICK_CONTAINER_BUTTON = 0x0C
            CLICK_CONTAINER = 0x0D
            CLOSE_CONTAINER = 0x0E
            CHANGE_CONTAINER_SLOT_STATE = 0x0F
            PLUGIN_MESSAGE = 0x10
            EDIT_BOOK = 0x11
            QUERY_ENTITY_TAG = 0x12
            INTERACT = 0x13
            JIGSAW_GENERATE = 0x14
            KEEP_ALIVE = 0x15
            LOCK_DIFFICULTY = 0x16
            SET_PLAYER_POSITION = 0x17
            SET_PLAYER_POSITION_AND_ROTATION = 0x18
            SET_PLAYER_ROTATION = 0x19
            SET_PLAYER_ON_GROUND = 0x1A
            MOVE_VEHICLE = 0x1B
            PADDLE_BOAT = 0x1C
            PICK_ITEM = 0x1D
            PING_REQUEST = 0x1E
            PLACE_RECIPE = 0x1F
            PLAYER_ABILITIES = 0x20
            PLAYER_ACTION = 0x21
            PLAYER_COMMAND = 0x22
            PLAYER_INPUT = 0x23
            PONG = 0x24
            CHANGE_RECIPE_BOOK_SETTINGS = 0x25
            SET_SEEN_RECIPE = 0x26
            RENAME_ITEM = 0x27
            RESOURCE_PACK_RESPONSE = 0x28
            SEEN_ADVANCEMENTS = 0x29
            SELECT_TRADE = 0x2A
            SET_BEACON_EFFECT = 0x2B
            SET_HELD_ITEM = 0x2C
            PROGRAM_COMMAND_BLOCK = 0x2D
            PROGRAM_COMMAND_BLOCK_MINECART = 0x2E
            SET_CREATIVE_MODE_SLOT = 0x2F
            PROGRAM_JIGSAW_BLOCK = 0x30
            PROGRAM_STRUCTURE_BLOCK = 0x31
            UPDATE_SIGN = 0x32
            SWING_ARM = 0x33
            TELEPORT_TO_ENTITY = 0x34
            USE_ITEM_ON = 0x35
            USE_ITEM = 0x36


# Словарь имён пакетов для отладки
PACKET_NAMES = {
    0x00: "Bundle Delimiter",
    0x01: "Spawn Entity",
    0x02: "Spawn Experience Orb",
    0x03: "Entity Animation",
    0x04: "Award Statistics",
    0x05: "Acknowledge Block Change",
    0x06: "Set Block Destroy Stage",
    0x07: "Block Entity Data",
    0x08: "Block Action",
    0x09: "Block Update",
    0x0A: "Boss Bar",
    0x0B: "Change Difficulty",
    0x0C: "Chunk Batch Finished",
    0x0D: "Chunk Batch Start",
    0x0E: "Chunk Biomes",
    0x0F: "Clear Titles",
    0x10: "Command Suggestions Response",
    0x11: "Commands",
    0x12: "Close Container",
    0x13: "Set Container Content",
    0x14: "Set Container Property",
    0x15: "Set Container Slot",
    0x16: "Set Cooldown",
    0x17: "Chat Suggestions",
    0x18: "Plugin Message",
    0x19: "Damage Event",
    0x1A: "Delete Message",
    0x1B: "Disconnect",
    0x1C: "Disguised Chat Message",
    0x1D: "Entity Event",
    0x1E: "Explosion",
    0x1F: "Unload Chunk",
    0x20: "Game Event",
    0x21: "Open Horse Screen",
    0x22: "Hurt Animation",
    0x23: "Initialize World Border",
    0x24: "Keep Alive",
    0x25: "Chunk Data and Update Light",
    0x26: "World Event",
    0x27: "Particle",
    0x28: "Update Light",
    0x29: "Login (Play)",
    0x2A: "Map Data",
    0x2B: "Merchant Offers",
    0x2C: "Update Entity Position",
    0x2D: "Update Entity Position and Rotation",
    0x2E: "Update Entity Rotation",
    0x2F: "Move Vehicle",
    0x30: "Open Book",
    0x31: "Open Screen",
    0x32: "Open Sign Editor",
    0x33: "Ping",
    0x34: "Ping Response",
    0x35: "Place Ghost Recipe",
    0x36: "Player Abilities",
    0x37: "Player Chat Message",
    0x38: "End Combat",
    0x39: "Enter Combat",
    0x3A: "Combat Death",
    0x3B: "Player Info Remove",
    0x3C: "Player Info Update",
    0x3D: "Look At",
    0x3E: "Synchronize Player Position",
    0x3F: "Update Recipe Book",
    0x40: "Remove Entities",
    0x41: "Remove Entity Effect",
    0x42: "Reset Score",
    0x43: "Remove Resource Pack",
    0x44: "Add Resource Pack",
    0x45: "Respawn",
    0x46: "Set Head Rotation",
    0x47: "Update Section Blocks",
    0x48: "Select Advancements Tab",
    0x49: "Server Data",
    0x4A: "Set Action Bar Text",
    0x4B: "Set Border Center",
    0x4C: "Set Border Lerp Size",
    0x4D: "Set Border Size",
    0x4E: "Set Border Warning Delay",
    0x4F: "Set Border Warning Distance",
    0x50: "Set Camera",
    0x51: "Set Held Item",
    0x52: "Set Center Chunk",
    0x53: "Set Render Distance",
    0x54: "Set Default Spawn Position",
    0x55: "Display Objective",
    0x56: "Set Entity Metadata",
    0x57: "Link Entities",
    0x58: "Set Entity Velocity",
    0x59: "Set Equipment",
    0x5A: "Set Experience",
    0x5B: "Set Health",
    0x5C: "Update Objectives",
    0x5D: "Set Passengers",
    0x5E: "Update Teams",
    0x5F: "Update Score",
    0x60: "Set Simulation Distance",
    0x61: "Set Subtitle Text",
    0x62: "Update Time",
    0x63: "Set Title Text",
    0x64: "Set Title Animation Times",
    0x65: "Entity Sound Effect",
    0x66: "Sound Effect",
    0x67: "Start Configuration",
    0x68: "Stop Sound",
    0x69: "System Chat Message",
    0x6A: "Set Tab List Header and Footer",
    0x6B: "Tag Query Response",
    0x6C: "Pickup Item",
    0x6D: "Teleport Entity",
    0x6E: "Set Ticking State",
    0x6F: "Step Tick",
    0x70: "Update Advancements",
    0x71: "Update Attributes",
    0x72: "Entity Effect",
    0x73: "Update Recipes",
    0x74: "Update Tags",
}