MAX_UPGRADE_LEVEL = 5
WIDTH, HEIGHT = 800, 600
FPS = 60

GAME_CAR_SIZE = (150, 60)
GARAGE_CAR_SIZE = (300, 120)
Buttons_Scale = 0.3

COLOR_TEXT = (240, 240, 240)
COLOR_GOLD = (255, 215, 0)
COLOR_DIAMOND = (0, 225, 255)
COLOR_HP_GREEN = (40, 200, 60)
COLOR_HP_RED = (220, 50, 50)
# Задний фон всех локаций
BACKGROUNDS = {
    "MAIN_MENU": "./Images/Menu_BG.png",
    "GARAGE": "./Images/Garage_BG.png",
    "LEVEL_SELECT": "./Images/LevelSelect_BG.png",
    "GAME": {
        1: "./Images/Back1.png",
        2: "./Images/Back2.png",
        3: "./Images/Back3.png",
        4: "./Images/Back4.png",
        5: "./Images/Back5.png"
    }
}
# Картинки апгрейдов машинки
CAR_SPRITES = {
    "base": "./Images/Base_Car.png",
    "armor": {
        1: "./Images/Hp1.png",
        2: "./Images/Hp2.png",
        3: "./Images/Hp3.png",
        4: "./Images/Hp4.png",
        5: "./Images/Hp5.png"
    },
    "weapon": {
        1: "./Images/Weapon1.png",
        2: "./Images/Weapon2.png",
        3: "./Images/Weapon3.png",
        4: "./Images/Weapon4.png",
        5: "./Images/Weapon5.png"
    },
    "front_ram": "./Images/Front_Taran.png",
    "rear_ram": "./Images/rear_taran.png",
    "magnet": "./Images/MAGNET.png"
}

# Картинки врагов и босса
ENEMY_SPRITES = {
    1: "./Images/Enemy1.png",
    2: "./Images/Enemy2.png",
    3: "./Images/Enemy3.png",
    4: "./Images/Enemy4.png",
    "boss": "./Images/Boss1.png"
}

# Картинки пуль
BULLET_SPRITES = {
    1: "./Images/Bullet1.png",
    2: "./Images/Bullet2.png",
    3: "./Images/Bullet3.png",
    4: "./Images/Bullet4.png",
    5: "./Images/Bullet5.png",
    "boss": "./Images/BossBullet.png"
}

ENEMY_SPAWN_PROBS = {
    1: [(1, 1.0)],  # 100% Enemy1
    2: [(1, 0.5), (2, 0.5)],  # 50% Enemy1, 50% Enemy2
    3: [(1, 0.2), (2, 0.3), (3, 0.5)],  # 20% Enemy1, 30% Enemy2, 50% Enemy3
    4: [(4, 0.5), (1, 0.166), (2, 0.167), (3, 0.167)],  # 50% Enemy4
    5: [(4, 1.0)]  # Волны Enemy4 перед Боссом
}

UPGRADE_COSTS_COINS = {
    "armor": [150, 450, 800, 1700, 2900],
    "wheels": [80, 200, 400, 800, 1500],
    "engine": [120, 300, 600, 1200, 2500],
    "weapon": [150, 350, 750, 1500, 3000]
}

# Цены спец-оборудования за алмазы
UPGRADE_COSTS_DIAMONDS = {
    "magnet": 15,
    "front_ram": 20,
    "rear_ram": 15
}

# Данные уровней
LEVELS_DATA = {
    1: {"name": "Уровень 1: Жаркий пустырь", "enemies": 5, "boss": False, "reward_coins": 150},
    2: {"name": "Уровень 2: Каменистый каньон", "enemies": 8, "boss": False, "reward_coins": 300},
    3: {"name": "Уровень 3: Озеро баланса и покоя", "enemies": 10, "boss": False, "reward_coins": 500},
    4: {"name": "Уровень 4: Трасса Ярости", "enemies": 12, "boss": False, "reward_coins": 800},
    5: {"name": "Уровень 5: Пустынные горы безысходности", "enemies": 8, "boss": True, "reward_coins": 2000}
}
