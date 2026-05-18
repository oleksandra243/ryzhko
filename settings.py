WIDTH = 1200
HEIGHT = 800
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RYZHKO_ORANGE = (255, 140, 0)
UI_DARK_GREEN = (20, 60, 20)
HEALTH_GREEN = (50, 205, 50)
HEALTH_RED = (220, 20, 60)
YELLOW = (255, 215, 0)
BONE_WHITE = (245, 245, 220)
ROBBER_GREY = (100, 100, 100)
LASER_RED = (255, 50, 50, 150)
HP_BAR_BG = (50, 50, 50)

PLAYER_SIZE = (80, 80)
PLAYER_SPEED = 4.0
BEAM_DAMAGE = 1.0
BEAM_RANGE = 200
MAGNET_RANGE = 0
DASH_POWER_LIMIT = 15.0

IRISKA_SIZE = (70, 70)
IRISKA_SPEED = 6.5
IRISKA_DAMAGE = 15.0
ULT_DURATION = 600
COST_ULT = 150

ENEMY_SPAWN_TIME = 1500
LEVEL_4_SPAWN = 1800  
LEVEL_4_ENEMY_SPEED = 0.65
HOUSE_MAX_HP = 100.0  
REPAIR_COST = 50   
REPAIR_AMOUNT = 30   
HOUSE_DAMAGE_PERCENT = 5
 
ENEMY_SIZE = (60, 60)
BOSS_SIZE = (220, 300)
MAX_ENEMIES_ON_MAP = 10
BONE_SIZE = (32, 32)
NUT_SIZE = (25, 25)
HOUSE_SIZE = (500, 350) 
FLOWER_SIZE = (40, 40) 
ROCK_SIZE = (20, 20)  
FLOWERS_COUNT = 25
ROCKS_COUNT = 15
GRASS_TILE_SIZE = (200, 160)
GROUND_TILE_SIZE = (150,110)
MENU_RYZHKO_BIG = (340, 340)
MENU_RYZHKO_SMALL = (210, 210)
MENU_BUTTON_WIDTH = 320
MENU_BUTTON_HEIGHT = 60 

PRICE_BASE_SPEED = 10
PRICE_BASE_BEAM = 15
PRICE_BASE_RANGE = 25
PRICE_BASE_MAGNET = 35
PRICE_BASE_HP = 40
PRICE_BASE_LIGHT = 50

PRICE_STEP_SPEED = 15
PRICE_STEP_BEAM = 15
PRICE_STEP_RANGE = 15
PRICE_STEP_MAGNET = 10
PRICE_STEP_HP = 20
RADIUS_BASE_LIGHT = 90
PRICE_STEP_LIGHT = 40
LIGHT_UPGRADE_STEP = 20

DARK_LEVELS = [3, 5]

ASSETS = {
    "player_run": [
        "assets/images/player/run_ryzhko1.png", 
        "assets/images/player/run_ryzhko2.png", 
        "assets/images/player/run_ryzhko3.png"
    ],
    "player_win": [
        "assets/images/player/win_ryzhko.png", 
        "assets/images/player/win_ryzhko1.png"
    ],
    "iriska_run": [
        "assets/images/player/run_iriska1.png",
        "assets/images/player/run_iriska2.png",
        "assets/images/player/run_iriska3.png"
    ],
    "crow_fly": [
        "assets/images/enemies/crow1.png", 
        "assets/images/enemies/crow2.png", 
        "assets/images/enemies/crow3.png"
    ],
    "mole": "assets/images/enemies/mole.png",
    "boss": "assets/images/enemies/boss.png",
    "nut": "assets/images/enemies/nut.png",
    "bone": "assets/images/bonuses/bone.png",

    "gameplay_music": "assets/music/gameplay1.mp3",
    "ryzhko_bark": "assets/sounds/ryzhko_bark.mp3",
    
    "ground": "assets/images/environment/ground.png", 
    "rock": "assets/images/environment/rock.png",
    "grass": "assets/images/environment/grass.png",
    "house": "assets/images/environment/house.png",

    "flowers": [
    "assets/images/environment/flower1.png",
    "assets/images/environment/flower2.png",
    "assets/images/environment/flower3.png",
    "assets/images/environment/flower4.png"
    ]
}

TRANSLATIONS = {
    "UA": {
        "title": "ДАЧНИЙ ДОЗОР: ПЕС РИЖКО", "subtitle": "Country Patrol: Ryzhko the Dog", 
        "new_game": "Нова гра", "continue": "Продовжити",
        "settings": "Налаштування", "guide": "Довідник", "exit": "Вихід", 
        "back": "Назад", "bones": "Кістки", "time": "Час", "level": "Рівень",
        "pause": "ПАУЗА", "success": "УСПІХ!", "fail": "ПРОГРАШ",
        "retry": "Ще раз", "menu": "Меню", "next": "Далі", "vol": "Музика",
        "lang": "Мова", "hp_house": "Міцність дому", "repair": "[R] Ремонт будинку - 50",
        "speed": "Швидкість бігу", "beam": "Сила лазера", "range": "Дальність лазера", 
        "magnet": "Магніт", "hp": "Макс. ХП", "ult": "Ульта", "light": "Радіус світла"
    },
    "EN": {
        "title": "COUNTRY PATROL: RYZHKO THE DOG", "subtitle": "Country Patrol: Ryzhko the Dog",
        "new_game": "New Game", "continue": "Continue",
        "settings": "Settings", "guide": "Guide", "exit": "Exit", 
        "back": "Back", "bones": "Bones", "time": "Time", "level": "Level",
        "pause": "PAUSE", "success": "SUCCESS!", "fail": "GAME OVER",
        "retry": "Retry", "menu": "Menu", "next": "Next", "vol": "Music",
        "lang": "Language", "hp_house": "House Health", "repair": "[R] Repair House - 50",
        "speed": "Speed", "beam": "Laser Damage", "range": "Laser Range", 
        "magnet": "Magnet Radius", "hp": "Max HP", "ult": "Ultimate", "light": "Light Radius"
    }
}