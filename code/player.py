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
        dx = self._read_input()
        self._animate(dx)
        self.vel_y = min(self.vel_y + 1, 10)
        dx, dy = self._collide_walls(world.walls, dx, self.vel_y)
        dx, dy = self._collide_platforms(world, dx, dy)
        self.rect.x += dx
        self.rect.y += dy
        return self._state(world)

    def _read_input(self):
        keys = pygame.key.get_pressed()
        jump = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        if jump and not self.jump_held and not self.in_air:
            self.vel_y = -15
            self.jump_held = True
            assets.jump_sound.play()
        if not jump:
            self.jump_held = False
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.direction = -1
            return -5
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.direction = 1
            return 5
        return 0

    def _animate(self, dx):
        if not dx:
            self.counter = self.index = 0
        else:
            self.counter += 1
            if self.counter > 3:
                self.counter = 0
                self.index = (self.index + 1) % len(assets.walk_right)
        frames = assets.walk_right if self.direction == 1 else assets.walk_left
        self.image = frames[self.index]

    def _hits(self, rect, dx, dy):
        return rect.colliderect(self.rect.x + dx, self.rect.y + dy, self.width, self.height)

    def _collide_walls(self, walls, dx, dy):
        self.in_air = True
        for wall in walls:  # сначала по горизонтали: подходим к стене вплотную
            if self._hits(wall, dx, 0):
                if dx > 0:
                    dx = wall.left - self.rect.right
                elif dx < 0:
                    dx = wall.right - self.rect.left
        for wall in walls:  # потом по вертикали
            if self._hits(wall, dx, dy):
                if self.vel_y < 0:
                    dy = wall.bottom - self.rect.top
                else:
                    dy = wall.top - self.rect.bottom
                    self.in_air = False
                self.vel_y = 0
        return dx, dy

    def _collide_platforms(self, world, dx, dy):
        for platform in world.platforms:
            if self._hits(platform.rect, dx, 0):
                dx = 0
            if not self._hits(platform.rect, 0, dy):
                continue
            if abs((self.rect.top + dy) - platform.rect.bottom) < 20:
                self.vel_y = 0
                dy = platform.rect.bottom - self.rect.top
            elif abs((self.rect.bottom + dy) - platform.rect.top) < 20:
                self.rect.bottom = platform.rect.top - 1
                self.in_air = False
                dy = 0
                self._ride(platform, world.walls)
        return dx, dy

    def _ride(self, platform, walls):
        carried = self.rect.move(platform.direction, 0)
        if platform.move_x and carried.collidelist(walls) == -1:
            self.rect = carried

    def _state(self, world):
        for group in (world.enemies, world.thorns):
            if pygame.sprite.spritecollide(self, group, False, pygame.sprite.collide_mask):
                return "dead"
        if pygame.sprite.spritecollide(self, world.exits, False):
            return "finished"
        return "alive"
