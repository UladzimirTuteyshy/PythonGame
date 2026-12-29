import pygame

import assets
from entities import make_mask


class Ball:
    def __init__(self, x, y):
        self.image = assets.walk_right[0]
        self.rect = self.image.get_rect(topleft=(x, y))
        self.width, self.height = self.image.get_size()
        self.mask = make_mask(self.image, 2)
        self.vel_y = 0
        self.direction = 1
        self.counter = 0
        self.index = 0
        self.in_air = True
        self.jump_held = False

    def update(self, world):
        """Двигает шарик. Возвращает "alive", "dead" или "finished"."""
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_SPACE] and not self.jump_held and not self.in_air:
            self.vel_y = -15
            self.jump_held = True
            assets.jump_sound.play()
        if not keys[pygame.K_SPACE]:
            self.jump_held = False

        if keys[pygame.K_a]:
            dx, self.direction = -5, -1
        elif keys[pygame.K_d]:
            dx, self.direction = 5, 1

        # анимация
        if dx:
            self.counter += 1
            if self.counter > 12:
                self.counter = 0
                self.index = (self.index + 1) % len(assets.walk_right)
        else:
            self.counter = self.index = 0
        frames = assets.walk_right if self.direction == 1 else assets.walk_left
        self.image = frames[self.index]

        # гравитация
        self.vel_y = min(self.vel_y + 1, 10)
        dy = self.vel_y

        # стены: шарик подходит к стене вплотную
        self.in_air = True
        for wall in world.walls:
            if wall.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                if dx > 0:
                    dx = wall.left - self.rect.right
                elif dx < 0:
                    dx = wall.right - self.rect.left
            if wall.colliderect(self.rect.x + dx, self.rect.y + dy, self.width, self.height):
                if self.vel_y < 0:
                    dy = wall.bottom - self.rect.top
                else:
                    dy = wall.top - self.rect.bottom
                    self.in_air = False
                self.vel_y = 0

        # движущиеся платформы
        for platform in world.platforms:
            if platform.rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                dx = 0
            if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                if abs((self.rect.top + dy) - platform.rect.bottom) < 20:
                    self.vel_y = 0
                    dy = platform.rect.bottom - self.rect.top
                elif abs((self.rect.bottom + dy) - platform.rect.top) < 20:
                    self.rect.bottom = platform.rect.top - 1
                    self.in_air = False
                    dy = 0
                    carried = self.rect.move(platform.direction, 0)
                    if platform.move_x and carried.collidelist(world.walls) == -1:
                        self.rect = carried

        self.rect.x += dx
        self.rect.y += dy

        for group in (world.enemies, world.thorns):
            if pygame.sprite.spritecollide(self, group, False, pygame.sprite.collide_mask):
                return "dead"
        if pygame.sprite.spritecollide(self, world.exits, False):
            return "finished"
        return "alive"
