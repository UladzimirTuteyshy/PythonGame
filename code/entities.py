"""Всё, что есть на уровне, кроме героя и стен."""
import math

import pygame

import assets
from constants import TILE_SIZE

CLIMB_LIMIT = 3 * TILE_SIZE


def make_mask(image, shrink=8):
    """Зона столкновения чуть меньше картинки, чтобы касания были честными."""
    width, height = image.get_size()
    small = pygame.transform.smoothscale(image, (width - shrink, height - shrink))
    mask = pygame.mask.Mask((width, height))
    mask.draw(pygame.mask.from_surface(small), (shrink // 2, shrink // 2))
    return mask


class StaticSprite(pygame.sprite.Sprite):
    """Шипы, монеты и порталы."""

    def __init__(self, image, shrink=4, **position):
        super().__init__()
        self.image = image
        self.rect = image.get_rect(**position)
        self.mask = make_mask(image, shrink)


class Platform(StaticSprite):
    RANGE = 50

    def __init__(self, x, y, move_x, move_y):
        super().__init__(assets.platform_img, topleft=(x, y))
        self.move_x = move_x
        self.move_y = move_y
        self.direction = 1
        self.counter = 0

    def update(self, walls):
        step_x, step_y = self.direction * self.move_x, self.direction * self.move_y
        probe = self.rect.move(step_x, step_y)
        if step_y < 0:  # над платформой должно оставаться место для героя
            probe.y -= TILE_SIZE + 1
            probe.height += TILE_SIZE + 1
        self.counter += 1
        if abs(self.counter) > self.RANGE or probe.collidelist(walls) != -1:
            self.direction *= -1
            self.counter *= -1
        else:
            self.rect.move_ip(step_x, step_y)


def glide(tick):
    """Гоблин: широкий полёт из стороны в сторону."""
    return 105 * math.sin(tick / 60), 14 * math.sin(tick / 18)


def hover(tick):
    """Электро: парит вверх и вниз."""
    return 0, 60 * math.sin(tick / 35)


def orbit(tick):
    """Песочный человек: кружит."""
    return 55 * math.sin(tick / 40), 45 * math.cos(tick / 40)


class Flyer(StaticSprite):
    def __init__(self, image, x, y, path):
        super().__init__(image, topleft=(x, y))
        self.home = (x, y)
        self.path = path
        self.tick = 0
        self.update([])

    def update(self, walls):
        self.tick += 1
        dx, dy = self.path(self.tick)
        self.rect.topleft = (self.home[0] + round(dx), self.home[1] + round(dy))


class Crawler(StaticSprite):
    """Осьминог и ящер: ходят по полу и забираются по стенам."""

    def __init__(self, image, x, y, speed):
        super().__init__(image, topleft=(x, y))
        self.upright = image
        self.climbing = {side: pygame.transform.rotate(image, 90 * side) for side in (-1, 1)}
        self.speed = speed
        self.direction = 1
        self.state = "walk"
        self.floor_y = y

    def update(self, walls):
        if self.state == "walk":
            self._walk(walls)
        elif self.state == "up":
            self._climb_up(walls)
        else:
            self._climb_down()
        self.image = self.upright if self.state == "walk" else self.climbing[self.direction]

    def _walk(self, walls):
        ahead = self.rect.move(self.direction * self.speed, 0)
        front = ahead.right - 1 if self.direction > 0 else ahead.left
        if ahead.collidelist(walls) != -1:
            self.state = "up"
        elif pygame.Rect(front, ahead.bottom, 1, 1).collidelist(walls) == -1:
            self.direction *= -1  # дальше нет пола
        else:
            self.rect = ahead

    def _climb_up(self, walls):
        higher = self.rect.move(0, -self.speed)
        beside = self.rect.move(self.direction * self.speed, 0).collidelist(walls) != -1
        if beside and higher.collidelist(walls) == -1 and self.floor_y - higher.y <= CLIMB_LIMIT:
            self.rect = higher
        else:
            self.state = "down"

    def _climb_down(self):
        self.rect.y = min(self.floor_y, self.rect.y + self.speed)
        if self.rect.y == self.floor_y:
            self.direction *= -1
            self.state = "walk"
