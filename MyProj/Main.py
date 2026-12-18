import sys
import pygame
from config import WIDTH, HEIGHT, FPS, BACKGROUNDS, UPGRADE_COSTS_COINS, UPGRADE_COSTS_DIAMONDS, \
    MAX_UPGRADE_LEVEL, Buttons_Scale

from database import DatabaseManager
from visuals import CarVisualizer, UIButton, Image_Button
from engine import GameEngine


class GameManager:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Overpowered Driving Simulator")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 18, bold=True)
        self.font_title = pygame.font.SysFont("arial", 28, bold=True)

        self.db = DatabaseManager()
        self.profile = self.db.load_profile()

        self.state = "MAIN_MENU"
        self.current_level = 1
        self.visualizer = CarVisualizer()
        self.bg_cache = {}
        self.engine = None

        self.car_surface = self.visualizer.build_car_surface(self.profile, in_garage=True)

        self.play_btn = Image_Button(WIDTH / 4, HEIGHT / 3.8, "./Images/Play.png", scale=Buttons_Scale)
        self.garage_btn = Image_Button(WIDTH / 4, HEIGHT / 2.2, "./Images/Garage_Button.png", scale=Buttons_Scale)
        self._init_buttons()

    def _init_buttons(self):
        self.level_buttons = []
        for lvl_id in range(1, 6):
            btn = UIButton(150, 120 + lvl_id * 60, 500, 45, f"[{lvl_id}] Level {lvl_id}", invisible=True)
            self.level_buttons.append(btn)
        self.level_back_btn = UIButton(300, 500, 200, 45, "Назад")
        self.garage_back_btn = UIButton(50, 520, 150, 40, "Назад")

        self.upgrade_buttons = {
            "armor": UIButton(400, 345, 40, 30, "+"),
            "wheels": UIButton(400, 380, 40, 30, "+"),
            "engine": UIButton(400, 415, 40, 30, "+"),
            "weapon": UIButton(400, 450, 40, 30, "+"),
            "magnet": UIButton(520, 345, 120, 30, "Купить"),
            "front_ram": UIButton(520, 385, 120, 30, "Купить"),
            "rear_ram": UIButton(520, 425, 120, 30, "Купить")
        }

    def get_background(self) -> pygame.Surface:
        key = (self.state, self.current_level) if self.state == "GAME" else self.state
        if key not in self.bg_cache:
            if self.state == "GAME":
                path = BACKGROUNDS["GAME"].get(self.current_level, BACKGROUNDS["GAME"][1])
            else:
                path = BACKGROUNDS.get(self.state, BACKGROUNDS["MAIN_MENU"])
            try:
                img = pygame.image.load(path).convert()
                self.bg_cache[key] = pygame.transform.scale(img, (WIDTH, HEIGHT))
            except FileNotFoundError:
                surf = pygame.Surface((WIDTH, HEIGHT))
                surf.fill((40, 40, 50))
                self.bg_cache[key] = surf
        return self.bg_cache[key]

    def buy_upgrade(self, cat: str):
        if cat in UPGRADE_COSTS_COINS:
            lvl = self.profile[f"lvl_{cat}"]
            if lvl < MAX_UPGRADE_LEVEL:
                cost = UPGRADE_COSTS_COINS[cat][lvl - 1]
                if self.profile["coins"] >= cost:
                    self.profile["coins"] -= cost
                    self.profile[f"lvl_{cat}"] += 1
                    self.db.save_profile(self.profile)
                    self.car_surface = self.visualizer.build_car_surface(self.profile, in_garage=True)
        elif cat in UPGRADE_COSTS_DIAMONDS:
            db_key = f"has_{cat}"
            if not self.profile[db_key]:
                cost = UPGRADE_COSTS_DIAMONDS[cat]
                if self.profile["diamonds"] >= cost:
                    self.profile["diamonds"] -= cost
                    self.profile[db_key] = True
                    self.db.save_profile(self.profile)
                    self.car_surface = self.visualizer.build_car_surface(self.profile, in_garage=True)

    def start_game(self, level_id):
        self.current_level = level_id
        self.engine = GameEngine(self.profile, level_id)
        self.state = "GAME"

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.db.save_profile(self.profile)
                pygame.quit()
                sys.exit()

            if self.state == "MAIN_MENU":
                if self.play_btn.is_clicked(event):
                    self.state = "LEVEL_SELECT"
                elif self.garage_btn.is_clicked(event):
                    self.state = "GARAGE"

            elif self.state == "LEVEL_SELECT":
                for i, btn in enumerate(self.level_buttons, 1):
                    if btn.is_clicked(event) and i <= self.profile["max_unlocked_level"]:
                        self.start_game(i)
                if self.level_back_btn.is_clicked(event):
                    self.state = "MAIN_MENU"

            elif self.state == "GARAGE":
                for cat, btn in self.upgrade_buttons.items():
                    if btn.is_clicked(event):
                        self.buy_upgrade(cat)
                if self.garage_back_btn.is_clicked(event):
                    self.state = "MAIN_MENU"

            elif self.state == "GAME":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_b:
                    self.db.save_profile(self.profile)
                    self.state = "MAIN_MENU"

    def draw_panel(self, surface, x, y, width, height, alpha=180):
        panel = pygame.Surface((width, height), pygame.SRCALPHA)
        panel.fill((20, 20, 30, alpha))
        surface.blit(panel, (x, y))

    def draw_garage(self):
        self.screen.blit(self.car_surface, (250, 150))
        self.draw_panel(self.screen, 80, 20, 640, 40, alpha=180)
        coins_txt = self.font.render(f"Монеты: {self.profile['coins']} | Алмазы: {self.profile['diamonds']}", True,
                                     (255, 215, 0))
        self.screen.blit(coins_txt, (100, 28))

        self.draw_panel(self.screen, 40, 330, 720, 180, alpha=190)
        categories = [("armor", "Броня", 340), ("wheels", "Колёса", 375), ("engine", "Двигатель", 410),
                      ("weapon", "Оружие", 445)]

        # Спец-оборудование за алмазы
        specials = [("magnet", "Магнит", 390), ("front_ram", "Передний Таран", 430), ("rear_ram", "Задний Таран", 470)]
        for key, name, y in specials:
            bought = self.profile[f"has_{key}"]
            cost = "Куплено" if bought else f"{UPGRADE_COSTS_DIAMONDS[key]} Алмазов"
            lbl = self.font.render(f"{name}: {cost}", True, (0, 225, 255))
            self.screen.blit(lbl, (60, y + 4))
            if not bought:
                btn = self.upgrade_buttons[key]
                btn.rect.topleft = (400, y + 2)
                btn.draw(self.screen, self.font)

        for key, name, y in categories:
            lvl = self.profile[f"lvl_{key}"]
            cost = f"{UPGRADE_COSTS_COINS[key][lvl - 1]}м" if lvl < 5 else "МАКС"
            lbl = self.font.render(f"{name} (Lvl {lvl}) - {cost}", True, (240, 240, 240))
            self.screen.blit(lbl, (60, y + 4))

            for i in range(5):
                color = (40, 200, 60) if i < lvl else (80, 80, 80)
                pygame.draw.rect(self.screen, color, (280 + i * 22, y + 6, 18, 16), border_radius=3)

            if lvl < 5:
                btn = self.upgrade_buttons[key]
                btn.rect.topleft = (400, y + 2)
                btn.draw(self.screen, self.font)

        self.garage_back_btn.rect.topleft = (50, 530)
        self.garage_back_btn.draw(self.screen, self.font)

    def draw_game(self):
        keys = pygame.key.get_pressed()
        scroll_speed = self.engine.handle_input(keys)
        self.engine.update(scroll_speed)

        # Отрисовка игрока

        car_game_surf = self.visualizer.build_car_surface(
            self.profile,
            in_garage=False,
            facing_right=self.engine.facing_right
        )
        self.screen.blit(car_game_surf, (self.engine.player_x - 75, self.engine.player_y - 30))

        # Отрисовка врагов
        for enemy in self.engine.enemies:
            self.screen.blit(enemy.image, enemy.rect.topleft)
            # Шкала здоровья врага
            hp_w = int((enemy.hp / enemy.max_hp) * enemy.rect.width)
            pygame.draw.rect(self.screen, (220, 50, 50), (enemy.rect.x, enemy.rect.y - 10, enemy.rect.width, 6))
            pygame.draw.rect(self.screen, (40, 200, 60), (enemy.rect.x, enemy.rect.y - 10, hp_w, 6))

        # Пули и монеты
        for b in self.engine.bullets:
            self.screen.blit(b.image, b.rect.topleft)
        for item in self.engine.loot:
            item.draw(self.screen)

        self.draw_panel(self.screen, 10, 10, 300, 50, alpha=180)
        hp_ratio = max(0, self.engine.player_hp / self.engine.player_max_hp)
        pygame.draw.rect(self.screen, (220, 50, 50), (20, 20, 200, 15))
        pygame.draw.rect(self.screen, (40, 200, 60), (20, 20, int(200 * hp_ratio), 15))
        txt = self.font.render(f"HP: {int(self.engine.player_hp)}/{self.engine.player_max_hp}", True, (255, 255, 255))
        self.screen.blit(txt, (20, 38))

        if self.engine.game_over:
            self.draw_panel(self.screen, 200, 200, 400, 150, alpha=220)
            t = self.font_title.render("ПОРАЖЕНИЕ! [B] - Меню", True, (255, 50, 50))
            self.screen.blit(t, (230, 250))
        elif self.engine.victory:
            self.draw_panel(self.screen, 200, 200, 400, 150, alpha=220)
            t = self.font_title.render("ПОБЕДА! [B] - Меню", True, (50, 255, 50))
            self.screen.blit(t, (250, 250))

    def render(self):
        self.screen.blit(self.get_background(), (0, 0))
        if self.state == "MAIN_MENU":
            self.play_btn.draw(self.screen)
            self.garage_btn.draw(self.screen)
        elif self.state == "LEVEL_SELECT":
            for i, btn in enumerate(self.level_buttons, 1):
                btn.draw(self.screen, self.font)
                unlocked = i <= self.profile["max_unlocked_level"]
                col = (255, 215, 0) if unlocked else (120, 120, 120)
                # t = self.font.render(LEVELS_DATA[i]["name"], True, col)
                # self.screen.blit(t, (170, 130 + i * 60))
            self.level_back_btn.draw(self.screen, self.font)
        elif self.state == "GARAGE":
            self.draw_garage()
        elif self.state == "GAME":
            self.draw_game()

        pygame.display.flip()

    def run(self):
        while True:
            self.clock.tick(FPS)
            self.handle_events()
            self.render()


if __name__ == "__main__":
    game = GameManager()
    game.run()
