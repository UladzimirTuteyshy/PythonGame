import pygame

import assets
from constants import TILE_SIZE


def make_mask(image, shrink=8):
    """Зона столкновения чуть меньше картинки, чтобы касания были честными."""
    width, height = image.get_size()
    small = pygame.transform.smoothscale(image, (width - shrink, height - shrink))
    mask = pygame.mask.Mask((width, height))
    mask.draw(pygame.mask.from_surface(small), (shrink // 2, shrink // 2))
    return mask


class StaticSprite(pygame.sprite.Sprite):
    """Шипы, монеты и порталы: картинка, которая не двигается."""

    def __init__(self, image, shrink=4, **position):
        super().__init__()
        self.image = image
        self.rect = image.get_rect(**position)
        self.mask = make_mask(image, shrink)


class Platform(StaticSprite):
    def __init__(self, x, y, move_x, move_y):
        super().__init__(assets.platform_img, topleft=(x, y))
        self.move_x = move_x
        self.move_y = move_y
        self.direction = 1
        self.counter = 0

    def update(self, walls):
        step_x, step_y = self.direction * self.move_x, self.direction * self.move_y
        probe = self.rect.move(step_x, step_y)
        if step_y < 0:  # над платформой должно оставаться место для шарика
            probe.y -= TILE_SIZE + 1
            probe.height += TILE_SIZE + 1
        self.counter += 1
        if abs(self.counter) > 50 or probe.collidelist(walls) != -1:
            self.direction *= -1
            self.counter *= -1
        else:
            self.rect.move_ip(step_x, step_y)


class Enemy(StaticSprite):
    def __init__(self, image, x, y, speed, move_x, move_y):
        super().__init__(image, topleft=(x, y))
        self.speed = speed
        self.move_x = move_x
        self.move_y = move_y
        self.counter = 0

    def update(self, walls):
        step = (self.speed * self.move_x, self.speed * self.move_y)
        self.counter += 1
        # разворот в конце маршрута или перед стеной
        if abs(self.counter) > TILE_SIZE or self.rect.move(step).collidelist(walls) != -1:
            self.speed *= -1
            self.counter *= -1
        else:
            self.rect.move_ip(step)
