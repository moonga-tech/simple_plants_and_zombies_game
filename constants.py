# Screen
SCREEN_WIDTH = 1100
SCREEN_HEIGHT = 650
FPS = 60
TITLE = "Plants vs Zombies By Manongo Tech"

# Grid
GRID_COLS = 9
GRID_ROWS = 5
CELL_SIZE = 100
GRID_OFFSET_X = 150
GRID_OFFSET_Y = 120

# Colors
WHITE       = (255, 255, 255)
BLACK       = (0,   0,   0)
GREEN       = (34,  139, 34)
DARK_GREEN  = (0,   100, 0)
LIGHT_GREEN = (144, 238, 144)
YELLOW      = (255, 215, 0)
ORANGE      = (255, 140, 0)
RED         = (220, 20,  60)

BLUE        = (30,  144, 255)
GRAY        = (169, 169, 169)
DARK_GRAY   = (80,  80,  80)
BROWN       = (139, 69,  19)
PURPLE      = (148, 0,   211)
SKY_BLUE    = (135, 206, 235)
LAWN_GREEN  = (124, 252, 0)
ZOMBIE_GREEN= (100, 160, 80)

# Sun
SUN_VALUE       = 25
SUN_FALL_SPEED  = 1.5
SUN_LIFETIME    = 8000   # ms
SUN_SPAWN_INTERVAL = 7000  # ms

# Plants
PLANTS: dict[str, dict] = {
    "Sunflower": {
        "cost": 50, "hp": 300, "color": YELLOW,
        "sun_production": 25, "sun_interval": 10000,
        "damage": 0, "shoot_interval": 0,
        "description": "Produces sun",
    },
    "Peashooter": {
        "cost": 100, "hp": 300, "color": GREEN,
        "sun_production": 0, "sun_interval": 0,
        "damage": 20, "shoot_interval": 1500,
        "description": "Shoots peas",
    },
    "Wallnut": {
        "cost": 50, "hp": 1500, "color": BROWN,
        "sun_production": 0, "sun_interval": 0,
        "damage": 0, "shoot_interval": 0,
        "description": "Blocks zombies",
    },
    "Snowpea": {
        "cost": 175, "hp": 300, "color": BLUE,
        "sun_production": 0, "sun_interval": 0,
        "damage": 20, "shoot_interval": 1500,
        "description": "Slows & shoots",
    },
    "Cherrybomb": {
        "cost": 150, "hp": 300, "color": RED,
        "sun_production": 0, "sun_interval": 0,
        "damage": 1800, "shoot_interval": 0,
        "description": "Explodes area",
    },
}

PLANT_NAMES = list(PLANTS.keys())

# Zombies
ZOMBIE_TYPES: dict[str, dict] = {
    "Normal": {
        "hp": 200, "speed": 0.4, "damage": 50,
        "attack_interval": 1000, "color": ZOMBIE_GREEN,
        "score": 10,
    },
    "Cone": {
        "hp": 560, "speed": 0.4, "damage": 50,
        "attack_interval": 1000, "color": ORANGE,
        "score": 25,
    },
    "Bucket": {
        "hp": 1300, "speed": 0.35, "damage": 75,
        "attack_interval": 900, "color": GRAY,
        "score": 50,
    },
    "Flag": {
        "hp": 200, "speed": 0.6, "damage": 50,
        "attack_interval": 1000, "color": RED,
        "score": 15,
    },
}

# Waves
WAVE_INTERVAL     = 30000  # ms between waves
INITIAL_SUN       = 150
PROJECTILE_SPEED  = 5
# UI
PANEL_HEIGHT      = 100
CARD_WIDTH        = 80
CARD_HEIGHT       = 90
