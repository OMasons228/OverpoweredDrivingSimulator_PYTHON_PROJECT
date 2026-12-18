import pygame
import random
import math
from config import (
    WIDTH, HEIGHT, ENEMY_SPRITES, BULLET_SPRITES, ENEMY_SPAWN_PROBS,
    LEVELS_DATA, GAME_CAR_SIZE
)


class Bullet:
    def __init__(self, x, y, direction, level, is_enemy=False, is_boss=False):
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = 12 if not is_enemy else 8
        self.is_enemy = is_enemy
        self.start_x = x
        self.max_distance = 300
        self.damage = level * 15 if not is_enemy else (40 if is_boss else level * 8)

        sprite_key = "boss" if is_boss else level
        path = BULLET_SPRITES.get(sprite_key, BULLET_SPRITES[1])
        try:
            img = pygame.image.load(path).convert_alpha()
            self.image = pygame.transform.scale(img, (30, 15))
            if direction < 0:
                self.image = pygame.transform.flip(self.image, True, False)
        except FileNotFoundError:
            self.image = pygame.Surface((15, 6))
            self.image.fill((255, 50, 50) if is_enemy else (255, 255, 0))

        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self, scroll_speed):
        self.x += self.direction * self.speed - scroll_speed
        self.rect.centerx = int(self.x)

    def is_expired(self):
        return abs(self.x - self.start_x) > self.max_distance


class Enemy:
    def __init__(self, x, y, level, is_boss=False):
        self.x = x
        self.y = y
        self.level = level
        self.is_boss = is_boss
        self.max_hp = 1500 if is_boss else level * 60
        self.hp = self.max_hp
        self.speed = 2 if is_boss else (3 + level * 0.5)
        self.ram_damage = 80 if is_boss else (level * 15)
        self.facing_right = False
        self.shoot_cooldown = 0

        sprite_key = "boss" if is_boss else level
        path = ENEMY_SPRITES.get(sprite_key, ENEMY_SPRITES[1])
        size = (260, 110) if is_boss else (140, 55)
        try:
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.flip(img, True, False)

            self.base_image = pygame.transform.scale(img, size)

        except FileNotFoundError:
            self.base_image = pygame.Surface(size)
            self.base_image.fill((200, 40, 40) if is_boss else (150, 50, 50))

        self.image = self.base_image
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self, player_x, scroll_speed):
        if self.x < player_x - 30:
            self.x += self.speed - scroll_speed
            self.facing_right = True
        elif self.x > player_x + 30:
            self.x -= self.speed + scroll_speed
            self.facing_right = False
        else:
            self.x -= scroll_speed

        if self.facing_right:
            self.image = pygame.transform.flip(self.base_image, True, False)
        else:
            self.image = self.base_image

        self.rect.center = (int(self.x), int(self.y))
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def try_shoot(self):
        if self.shoot_cooldown <= 0:
            self.shoot_cooldown = random.randint(60, 120) if not self.is_boss else 35
            dir_val = 1 if self.facing_right else -1
            return Bullet(self.x, self.y, dir_val, self.level, is_enemy=True, is_boss=self.is_boss)
        return None


class LootItem:
    def __init__(self, x, y, is_diamond=False):
        self.x = x
        self.y = y
        self.is_diamond = is_diamond
        self.radius = 12
        self.rect = pygame.Rect(x - 12, y - 12, 24, 24)

    def update(self, scroll_speed, player_x, player_y, has_magnet):
        self.x -= scroll_speed
        mag_radius = 180 if has_magnet else 40
        dist = math.hypot(player_x - self.x, player_y - self.y)
        if dist < mag_radius:
            self.x += (player_x - self.x) * 0.15
            self.y += (player_y - self.y) * 0.15
        self.rect.center = (int(self.x), int(self.y))

    def draw(self, surface):
        color = (0, 225, 255) if self.is_diamond else (255, 215, 0)
        pygame.draw.circle(surface, color, self.rect.center, self.radius)


class GameEngine:
    def __init__(self, profile, level_id):
        self.profile = profile
        self.level_id = level_id
        self.level_info = LEVELS_DATA[level_id]

        self.player_x = 200
        self.player_y = 350
        self.player_max_hp = 100 + profile["lvl_armor"] * 175
        self.player_hp = self.player_max_hp
        self.speed = 5 + profile["lvl_wheels"] * 2

        self.bullets = []
        self.enemies = []
        self.loot = []
        self.shoot_cooldown = 0
        self.game_over = False
        self.victory = False
        self.boss_spawned = False
        self.distance_traveled = 0
        self.facing_right = True
        self._spawn_initial_enemies()

    def _spawn_initial_enemies(self):
        probs = ENEMY_SPAWN_PROBS.get(self.level_id, ENEMY_SPAWN_PROBS[1])
        total_enemies = self.level_info["enemies"]
        for i in range(total_enemies):
            spawn_x = self.player_x + random.randint(400, 1200) if i % 2 == 0 else self.player_x - random.randint(300,
                                                                                                                  700)
            spawn_y = random.randint(260, 440)
            lvl_choice = random.choices([p[0] for p in probs], weights=[p[1] for p in probs])[0]
            self.enemies.append(Enemy(spawn_x, spawn_y, lvl_choice))

    def handle_input(self, keys):
        scroll = 0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            scroll = self.speed
            self.distance_traveled += scroll
            self.facing_right = True  # Смотрим вправо
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            scroll = -self.speed * 0.6
            self.distance_traveled += scroll
            self.facing_right = False  # Смотрим влево (назад)

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.player_y = max(220, self.player_y - 4)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.player_y = min(480, self.player_y + 4)

        if keys[pygame.K_SPACE]:
            self.shoot()

        return scroll

    def shoot(self):
        if self.shoot_cooldown <= 0:
            self.shoot_cooldown = max(10, 30 - self.profile["lvl_weapon"] * 3)
            # Пуля летит туда, куда повернута машина (-1 если назад, 1 если вперед)
            direction = 1 if self.facing_right else -1
            bullet_x = self.player_x + (60 if self.facing_right else -60)
            self.bullets.append(Bullet(bullet_x, self.player_y - 10, direction, self.profile["lvl_weapon"]))

    def update(self, scroll_speed):
        if self.game_over or self.victory:
            return

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Спавн босса в 5 уровне
        if self.level_info["boss"] and not self.boss_spawned and len(self.enemies) == 0:
            self.boss_spawned = True
            self.enemies.append(Enemy(self.player_x + 600, 350, 5, is_boss=True))

        # Обновление пуль
        for b in self.bullets[:]:
            b.update(scroll_speed)
            if b.is_expired():
                self.bullets.remove(b)

        # Обновление врагов
        player_rect = pygame.Rect(self.player_x - 60, self.player_y - 25, 120, 50)
        for enemy in self.enemies[:]:
            enemy.update(self.player_x, scroll_speed)
            b = enemy.try_shoot()
            if b:
                self.bullets.append(b)

            # Таран
            if enemy.rect.colliderect(player_rect):
                ram_mult = 1.0
                if self.profile["has_rear_ram"] and enemy.x < self.player_x:
                    ram_mult = 1.5
                elif self.profile["has_front_ram"] and enemy.x >= self.player_x:
                    ram_mult = 1.2

                enemy.hp -= 20 * ram_mult
                self.player_hp -= enemy.ram_damage * 0.3
                if enemy.hp <= 0:
                    self._on_enemy_killed(enemy)

        # Попадания пуль
        for b in self.bullets[:]:
            if b.is_enemy:
                if player_rect.collidepoint(b.x, b.y):
                    self.player_hp -= b.damage
                    if b in self.bullets:
                        self.bullets.remove(b)
            else:
                for enemy in self.enemies:
                    if enemy.rect.collidepoint(b.x, b.y):
                        enemy.hp -= b.damage
                        if b in self.bullets:
                            self.bullets.remove(b)
                        if enemy.hp <= 0:
                            self._on_enemy_killed(enemy)
                        break

        # Сбор монет/алмазов
        for item in self.loot[:]:
            item.update(scroll_speed, self.player_x, self.player_y, self.profile["has_magnet"])
            if player_rect.collidepoint(item.x, item.y):
                if item.is_diamond:
                    self.profile["diamonds"] += 1
                else:
                    self.profile["coins"] += 20
                self.loot.remove(item)

        # Условия победы/поражения
        if self.player_hp <= 0:
            self.game_over = True
        elif len(self.enemies) == 0 and (not self.level_info["boss"] or self.boss_spawned):
            self.victory = True
            self.profile["coins"] += self.level_info["reward_coins"]
            if self.level_id == self.profile["max_unlocked_level"] and self.profile["max_unlocked_level"] < 5:
                self.profile["max_unlocked_level"] += 1

    def _on_enemy_killed(self, enemy):
        if enemy in self.enemies:
            self.enemies.remove(enemy)
        for _ in range(random.randint(2, 5)):
            self.loot.append(LootItem(enemy.x + random.randint(-20, 20), enemy.y + random.randint(-10, 10)))
        if random.random() < 0.15:
            self.loot.append(LootItem(enemy.x, enemy.y, is_diamond=True))
