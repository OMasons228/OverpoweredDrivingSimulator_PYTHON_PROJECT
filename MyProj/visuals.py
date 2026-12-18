import pygame
from config import CAR_SPRITES, GAME_CAR_SIZE, GARAGE_CAR_SIZE


class UIButton:
    def __init__(self, x: int, y: int, width: int, height: int, text: str,
                 color_normal=(50, 50, 65), color_hover=(80, 80, 110),
                 text_color=(255, 255, 255), invisible=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color_normal = color_normal
        self.color_hover = color_hover
        self.text_color = text_color
        self.invisible = invisible

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if self.invisible:
            return
        mouse_pos = pygame.mouse.get_pos()
        color = self.color_hover if self.rect.collidepoint(mouse_pos) else self.color_normal
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (140, 140, 160), self.rect, width=2, border_radius=8)
        txt_surf = font.render(self.text, True, self.text_color)
        surface.blit(txt_surf, txt_surf.get_rect(center=self.rect.center))

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class Image_Button:
    def __init__(self, x, y, image_path, scale=1.0):
        try:
            original_image = pygame.image.load(image_path).convert_alpha()
            width = int(original_image.get_width() * scale)
            height = int(original_image.get_height() * scale)
            self.image = pygame.transform.scale(original_image, (width, height))
        except FileNotFoundError:
            self.image = pygame.Surface((180, 50))
            self.image.fill((100, 100, 150))
        self.rect = self.image.get_rect(topleft=(x, y))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False


class CarVisualizer:
    def __init__(self):
        self.cache = {}

    def _load_image(self, path: str, target_size: tuple, in_garage: bool = False) -> pygame.Surface:
        key = (path, target_size)
        if key not in self.cache:
            try:
                img = pygame.image.load(path).convert_alpha()
                self.cache[key] = pygame.transform.scale(img, target_size)
            except FileNotFoundError:
                surf = pygame.Surface(target_size, pygame.SRCALPHA)
                if in_garage:
                    surf.fill((100, 100, 100, 150))
                else:
                    surf.fill((0, 0, 0, 0))
                self.cache[key] = surf
        return self.cache[key]

    def build_car_surface(self, profile: dict, in_garage: bool = True, facing_right: bool = True) -> pygame.Surface:
        base_w, base_h = GARAGE_CAR_SIZE if in_garage else GAME_CAR_SIZE

        extra_w = int(base_w * 0.4)
        extra_h = int(base_h * 0.8)
        canvas_w = base_w + extra_w
        canvas_h = base_h + extra_h

        compiled = pygame.Surface((canvas_w, canvas_h), pygame.SRCALPHA)

        offset_x = extra_w // 2
        offset_y = extra_h // 2 - (20 if in_garage else 1)

        base_img = self._load_image(CAR_SPRITES["base"], (base_w, base_h))
        compiled.blit(base_img, (offset_x, offset_y))

        armor_lvl = profile.get("lvl_armor", 1)
        if armor_lvl in CAR_SPRITES["armor"]:
            armor_img = self._load_image(CAR_SPRITES["armor"][armor_lvl], (base_w, base_h))
            compiled.blit(armor_img, (offset_x, offset_y))

        elem_w = int(base_w * 0.6)
        elem_h = int(base_h * 0.6)

        weapon_lvl = profile.get("lvl_weapon", 1)
        if weapon_lvl in CAR_SPRITES["weapon"]:
            weapon_img = self._load_image(CAR_SPRITES["weapon"][weapon_lvl], (int(base_w * 0.4), int(base_h * 0.6)))
            wx = offset_x + int(base_w * 0.25)
            wy = offset_y - int(base_h * 0.37)
            compiled.blit(weapon_img, (wx, wy))

        if profile.get("has_magnet"):
            magnet_img = self._load_image(CAR_SPRITES["magnet"], (int(base_w * 0.2), int(base_h * 0.3)))
            mx = offset_x + int(base_w * 0.2)
            my = offset_y - int(base_h * 0.15)
            compiled.blit(magnet_img, (mx, my))

        if profile.get("has_front_ram"):
            ram_f_img = self._load_image(CAR_SPRITES["front_ram"], (elem_w, elem_h))
            rx = offset_x + base_w - int(elem_w * 0.9)
            ry = offset_y + int(base_h * 0.3)
            compiled.blit(ram_f_img, (rx, ry))

        if profile.get("has_rear_ram"):
            ram_r_img = self._load_image(CAR_SPRITES["rear_ram"], (elem_w, elem_h))
            rx = offset_x - int(elem_w * 0.4)
            ry = offset_y + int(base_h * 0.3)
            compiled.blit(ram_r_img, (rx, ry))
        if not facing_right and not in_garage:
            compiled = pygame.transform.flip(compiled, True, False)
        return compiled
