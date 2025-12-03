SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
FPS = 60
CAPTION = "NTSCave"
PIXELS = 64
TILE_SIZE = 21
BACKGROUND_COLOR = (0, 0, 0)

# Debug settings
DEBUG_FONT = "Arial"
DEBUG_FONT_SIZE = 20


DEBUG_POSITION = (10, 10)
FPS_POSITION = (10, 40)
PLAYER_POSITION = (10, 70)
CURRENT_LOCATION_POSITION = (10, 100)


DEBUG_COLOR = (255, 255, 255)
DEBUG_HIGHLIGHT_TXT = (255, 0, 0)

DEBUG_HIGHLIGHT_COLLISIONS = (255, 0, 0)
DEBUG_HIGHLIGHT_CAVE_ENTENCE = (0, 255, 0)
DEBUG_HIGHLIGHT_SHOP1_ENTENCE = (0, 0, 255)
DEBUG_HIGHLIGHT_SHOP2_ENTENCE = (255, 255, 0)
DEBUG_HIGHLIGHT_INN_ENTENCE = (255, 0, 255)
DEBUG_HIGHLIGHT_STAIRS = (0, 255, 255)
DEBUG_HIGHLIGHT_SPIKES = (255, 165, 0)
STAIR_TRANSITION_THRESHOLD = 0.5


# Basic Constants
MILLISECONDS_PER_SECOND = 1000
FILL_COLOR = (0, 0, 0)

# Transition text
TRANSITION_BUTTON = "E"

ITEM_SHOP = "enter_shop1"
WEAPON_SHOP = "enter_shop2"
INN = "enter_inn"
CAVE = "enter_cave"

TRANSITION_CAVE_TEXT = f"Press {TRANSITION_BUTTON} to enter cave"
TRANSITION_SHOP1_TEXT = f"Press {TRANSITION_BUTTON} to enter item shop"
TRANSITION_SHOP2_TEXT = f"Press {TRANSITION_BUTTON} to enter weapon shop"
TRANSITION_INN_TEXT = f"Press {TRANSITION_BUTTON} to enter inn"
TRANSITION_STAIR_TEXT = f"Press {TRANSITION_BUTTON} to descend deeper"
TRANSITION_TEXT_COLOR = (255, 255, 255)
TRANSITION_TEXT_BACKGROUND = (0, 0, 0, 128)
# Player location
VILLAGE = "village"
DUNGEON = "dungeon"

# Starter village
STARTER_VILLAGE_PATH = "assets/start_map/map/village.tmx"
# Camera settings
ZOOM_LEVEL = 3
ZOOM_SPEED = 0.05

# Render settings
RENDER_MARGIN = 2

# Player 
# Animation states
PLAYER_START_X = 439
PLAYER_START_Y = 753

PLAYER_WIDTH = 14
PLAYER_HEIGHT = 20

PLAYER_SPEED = 3
IDLE = "idle"
WALK = "walk"
ATTACK = "attack"
HURT = "hurt"
DEATH = "death"

# Animation speeds (frames per second)
ANIMATION_SPEEDS = {
    IDLE: 8,
    # WALK: 12,
    # ATTACK: 10,
    # HURT: 6,
    # DEATH: 5
}

# Character settings
CHARACTER_SPRITE_SIZE = (64, 64)
SHADOW_OFFSET = (0, 10)






















# Background images
BACKGROUND_IMAGES = [
        ["wallcorner_topleft","frontwall_center","frontwall_center","frontwall_center","frontwall_center","frontwall_center","frontwall_center","wallcorner_topright"],
        ["wall_left","floor","floor","floor","floor","floor","floor","wall_right"],
        ["wall_left","floor2","floor","floor","floor","floor","floor","wall_right","frontwall_left","frontwall_center","frontwall_right"],
        ["wall_left","floor3", "floor","floor","floor","floor","floor","wall_right"],
        ["wall_left","floor3","floor2","floor3","stairs_down","floor","floor3","wall_right"],
        ["wall_left","floor3","floor2","floor3","floor","floor","floor3","wall_right"],
        ["wall_left","floor3","floor","spike","spike1","spike2","spike3","wall_right"],
        ["wallcorner_bottomleft","wall_bottom","wall_bottom","wall_bottom","wall_bottom","wall_bottom","wall_bottom","wallcorner_bottomright"],
]

MAP_SKELETONS = [
    [None, "frontwall_center", None],
    [None, "wallcorner_topleft", None],
    ["wallcorner_topleft", "wallcorner_left", None],
    ["wall_left", "floor", "floor"],
    ["wall_left", "frontwall_center", None],
    ["wall_left", "frontwall_center", None],
]

COLLISIONS = [
                "frontwall_center", "frontwall_left", "frontwall_right",
                "singlewall_bottom_connected", "singlewall_left_connected",
                "singlewall_right_connected", "singlewall_top_connected",
                "void_connection_topleft", "wall_single",
                "wallcorner_topleft", "wallcorner_topright"
]

MAP = BACKGROUND_IMAGES

roomHeight = 20
roomWidth = 20

SURFACE_WIDTH = PIXELS * len(MAP)
SURFACE_HEIGHT = PIXELS * max([len(y) for y in MAP])

MAX_GENERATION_ATTEMPTS = 100
MINIMUM_ROOM_SIZE = 20

MIN_FLOOR_TILES = 30
MAX_FLOOR_TILES = 500

MINIMUM_ROOM_SIZE_INCREASE = 10
MAXIMUM_ROOM_SIZE_INCREASE = 20
SPIKE_TILE_NAME = "spike0"
SPIKE_CHANCE = 0.05


SPIKE_ANIMATION_DELAY = 0.5 
SPIKE_FRAMES = ["spike0", "spike1", "spike2", "spike3"]
SPIKE_ANIMATION_SPEED = 0.125  # seconds per frame (4 frames × 0.125s = 0.5s total)
DUNGEON_PATH = "assets/img/dungeon/tiles"

PLAYER_HITBOX_X_OFFSET  = 5
PLAYER_HITBOX_Y_OFFSET  = 0
PLAYER_HITBOX_WIDTH = 20
PLAYER_HITBOX_HEIGHT = 25
# Health bar display constants
HEALTH_BAR_X_BUFFER = 20
HEALTH_BAR_Y_BUFFER = 20
HEALTH_BAR_WIDTH = 200
HEALTH_BAR_HEIGHT = 20
HEALTH_BAR_BG_COLOR = (0, 0, 0)
HEALTH_BAR_FILL_COLOR = (200, 0, 0)
HEALTH_BAR_TEXT_COLOR = (255, 255, 255)
HEALTH_BAR_FONT_SIZE = 24
# Threshold for stair transitions (20% overlap required)
STAIR_TRANSITION_THRESHOLD = 0.2
ENEMY_DAMAGE_COOLDOWN = 0.5
ENEMY_ANIMATION_SPEED = 0.1  # seconds per frame
ENEMY_WIDTH = 20
ENEMY_HEIGHT = 20
ENEMY_HITBOX_X_OFFSET = 30
ENEMY_HITBOX_Y_OFFSET = 45
ENEMY_HITBOX_WIDTH = 20
ENEMY_HITBOX_HEIGHT = 20
ENEMY_SPEED = 2
ENEMY_MAX_HEALTH = 100
ENEMY_DIRECTION_CHANGE_TIME = 2.0  # seconds

ENEMY_IDLE_FRAMES = "assets/animations/enemy/ToxicSlime/ToxicSlime_Idle.png"
ENEMY_MOVE_FRAMES = "assets/animations/enemy/ToxicSlime/ToxicSlime_Move.png"
ENEMY_ATTACK_FRAMES = "assets/animations/enemy/ToxicSlime/ToxicSlime_Attack.png"
ENEMY_HURT_FRAMES = "assets/animations/enemy/ToxicSlime/ToxicSlime_Hurt.png"
ENEMY_DEATH_FRAMES = "assets/animations/enemy/ToxicSlime/ToxicSlime_Death.png"
ENEMY_ALERT_FRAMES = "assets/animations/enemy/ToxicSlime/ToxicSlime_Alert.png"

ENEMY_DETECTION_RANGE = 100  # pixels
ENEMY_ATTACK_RANGE = 50  # pixels
ENEMY_ATTACK_COOLDOWN = 1.0  # seconds


PLAYER_MAX_HEALTH = 100
PLAYER_DAMAGE = 70
PLAYER_ATTACK_COOLDOWN = 0.5  # seconds
PLAYER_ATTACK_RANGE = 100  # pixels
PLAYER_ATTACK_DURATION = 0.5  # seconds
PLAYER_INVINCIBILITY_DURATION = 3.0  # seconds after being hit
PLAYER_RESPAWN_TIME = 2.0  # seconds after death
PLAYER_SPIKE_DAMAGE = 5  # Damage taken when stepping on spikes
MIN_ENEMIES = 1
MAX_ENEMIES = 1

# Enemy behavior
ENEMY_DAMAGE = 1
ENEMY_SPEED = 40
ENEMY_DETECTION_RANGE = 200
ENEMY_ATTACK_RANGE = 20
ENEMY_ATTACK_COOLDOWN = 1000  # ms between attacks
ENEMY_KNOCKBACK = 15

# Enemy health
ENEMY_MAX_HEALTH = 100
ENEMY_HURT_DURATION = 400  # ms
ENEMY_DEATH_DURATION = 1000  # ms

# Animation
ENEMY_ANIMATION_SPEED = 0.15  # seconds per frame

PLAYER_ATTACK_DAMAGE = 70
PLAYER_ATTACK_COOLDOWN = 500  # milliseconds
PLAYER_ATTACK_RANGE = 50  # pixels