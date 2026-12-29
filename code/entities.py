"""Всё, что есть на уровне, кроме героя и стен."""
import math

import pygame

import assets
from constants import TILE_SIZE

CRAWL_RANGE = 4  # на сколько клеток ползун отходит от старта
CRAWL_STEP = 2   # на выступ какой высоты он забирается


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


def chaos(tick):
    """Гоблин: мечется без видимого порядка."""
    x = 65 * math.sin(tick / 47) + 40 * math.sin(tick / 19)
    y = 22 * math.sin(tick / 23) + 14 * math.sin(tick / 11)
    return x, y


def figure_eight(tick):
    """Электро: летает восьмёркой, по горизонтали и вертикали."""
    return 75 * math.sin(tick / 55), 50 * math.sin(tick / 27.5)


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


def surface_path(x, y, walls):
    """Маршрут по поверхности: по полу, вверх на выступ, по нему и вниз."""
    solid = {(wall.x // TILE_SIZE, wall.y // TILE_SIZE) for wall in walls}
    start, floor = x // TILE_SIZE, y // TILE_SIZE

    def height(col):
        """Ряд свободной клетки над поверхностью или None, если пути нет."""
        if (col, floor + 1) not in solid:
            return None
        row = floor
        while (col, row) in solid:
            row -= 1
        return row if floor - row <= CRAWL_STEP else None

    def can_go(here, there):
        """Есть ли свободная дорога в соседнюю колонку."""
        rows = height(here), height(there)
        return None not in rows and not {(here, min(rows)), (there, min(rows))} & solid

    if height(start) is None:
        return [(x, y)]  # под ползуном нет пола: стоит на месте
    left = right = start
    while start - left < CRAWL_RANGE and can_go(left, left - 1):
        left -= 1
    while right - start < CRAWL_RANGE and can_go(right, right + 1):
        right += 1
    row = height(left)
    points = [(left, row)]
    for col in range(left + 1, right + 1):
        next_row = height(col)
        if next_row < row:  # выступ впереди: вверх по стене, потом на него
            points += [(col - 1, next_row), (col, next_row)]
        elif next_row > row:  # край выступа: вперёд, потом вниз по стене
            points += [(col, row), (col, next_row)]
        else:
            points.append((col, row))
        row = next_row
    return [(col * TILE_SIZE, line * TILE_SIZE) for col, line in points]


class Crawler(StaticSprite):
    """Осьминог и ящер: ползают по полу, стенам и верху выступов."""

    def __init__(self, image, x, y, speed, walls):
        super().__init__(image, topleft=(x, y))
        self.upright = image
        self.turned = {angle: pygame.transform.rotate(image, angle) for angle in (-90, 90)}
        self.speed = speed
        self.path = surface_path(x, y, walls)
        self.target = 0
        self.step = 1
        if (x, y) in self.path:
            self.target = self.path.index((x, y))

    def update(self, walls):
        for _ in range(self.speed):
            self._move_one_pixel()

    def _move_one_pixel(self):
        if len(self.path) < 2:
            return
        if self.rect.topleft == self.path[self.target]:
            if not 0 <= self.target + self.step < len(self.path):
                self.step = -self.step
            self.target += self.step
        goal_x, goal_y = self.path[self.target]
        dx = (goal_x > self.rect.x) - (goal_x < self.rect.x)
        dy = (goal_y > self.rect.y) - (goal_y < self.rect.y)
        self.rect.move_ip(dx, dy)
        self.image = self._pose(dy)

    def _pose(self, dy):
        """На стене картинка повёрнута ногами к стене."""
        if not dy:
            return self.upright
        return self.turned[90 if (dy < 0) == (self.step > 0) else -90]
