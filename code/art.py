"""Вся графика игры, кроме злодеев, рисуется здесь кодом."""
import math
import random

import pygame

from constants import *

K = 4  # рисуем в 4 раза крупнее и уменьшаем, чтобы края были гладкими


def canvas(width, height):
    return pygame.Surface((width * K, height * K), pygame.SRCALPHA)


def smooth(surface):
    width, height = surface.get_size()
    return pygame.transform.smoothscale(surface, (width // K, height // K))


def ball(angle, size=TILE_SIZE):
    """Красный мячик на всю клетку: прозрачных полей по бокам нет."""
    s = canvas(size, size)
    c = size * K // 2
    pygame.draw.circle(s, (120, 10, 20), (c, c), c)
    pygame.draw.circle(s, (225, 35, 45), (c, c), int(c * 0.88))
    for side in (0, math.pi):  # две метки показывают вращение
        x = c + math.cos(angle + side) * c * 0.62
        y = c + math.sin(angle + side) * c * 0.62
        pygame.draw.circle(s, (255, 190, 60), (int(x), int(y)), int(c * 0.14))
    pygame.draw.circle(s, (255, 150, 150), (int(c * 0.68), int(c * 0.62)), int(c * 0.2))
    return smooth(s)


def wall():
    s = canvas(TILE_SIZE, TILE_SIZE)
    size = TILE_SIZE * K
    s.fill((38, 52, 92))
    pygame.draw.rect(s, (74, 102, 160), (4, 4, size - 8, size - 8), border_radius=14)
    pygame.draw.rect(s, (112, 146, 210), (12, 10, size - 24, 14), border_radius=7)
    return smooth(s)


def platform():
    s = canvas(TILE_SIZE, TILE_SIZE // 2)
    width, height = s.get_size()
    pygame.draw.rect(s, (70, 40, 20), (0, 0, width, height), border_radius=16)
    pygame.draw.rect(s, (235, 160, 60), (5, 5, width - 10, height - 10), border_radius=12)
    for x in (width // 5, width // 2, width * 4 // 5):
        pygame.draw.circle(s, (110, 70, 30), (x, height // 2), 6)
    return smooth(s)


def spikes():
    s = canvas(TILE_SIZE, TILE_SIZE)
    size = TILE_SIZE * K
    for i in range(3):
        left, right = i * size // 3, (i + 1) * size // 3
        middle = (left + right) // 2
        pygame.draw.polygon(s, (205, 215, 230), [(left, size), (middle, size // 3), (middle, size)])
        pygame.draw.polygon(s, (120, 130, 155), [(middle, size), (middle, size // 3), (right, size)])
    pygame.draw.rect(s, (90, 95, 115), (0, size - 12, size, 12))
    return smooth(s)


def coin():
    side = TILE_SIZE // 2
    s = canvas(side, side)
    c = side * K // 2
    pygame.draw.circle(s, (185, 120, 0), (c, c), c)
    pygame.draw.circle(s, (255, 205, 40), (c, c), int(c * 0.8))
    pygame.draw.rect(s, (255, 240, 160), (c - 4, c // 2, 8, c), border_radius=4)
    return smooth(s)


def portal():
    s = canvas(TILE_SIZE, int(TILE_SIZE * 1.5))
    rect = s.get_rect()
    colors = ((90, 30, 160), (150, 60, 220), (205, 120, 255), (245, 220, 255))
    for i, color in enumerate(colors):
        pygame.draw.ellipse(s, color, rect.inflate(-i * 30, -i * 46))
    return smooth(s)


def heart():
    s = canvas(30, 30)
    for x in (38, 82):
        pygame.draw.circle(s, (230, 40, 70), (x, 42), 32)
    pygame.draw.polygon(s, (230, 40, 70), [(8, 54), (112, 54), (60, 112)])
    pygame.draw.circle(s, (255, 160, 175), (30, 34), 9)
    return smooth(s)


SKIES = [((18, 22, 58), (62, 46, 104)), ((8, 40, 56), (24, 92, 98)),
         ((48, 18, 46), (128, 54, 66)), ((10, 12, 30), (36, 52, 92))]


def background(number):
    """Ночной город. У каждого номера свои цвета и дома."""
    top, bottom = SKIES[number % len(SKIES)]
    s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
    for y in range(SCREEN_HEIGHT):
        color = [a + (b - a) * y // SCREEN_HEIGHT for a, b in zip(top, bottom)]
        pygame.draw.line(s, color, (0, y), (SCREEN_WIDTH, y))
    rng = random.Random(number)
    for _ in range(70):
        pygame.draw.circle(s, (170, 180, 215), (rng.randrange(SCREEN_WIDTH), rng.randrange(300)), 1)
    x = 0
    while x < SCREEN_WIDTH:
        width, height = rng.randrange(60, 130), rng.randrange(120, 340)
        shade = [v // 2 for v in top]
        pygame.draw.rect(s, shade, (x, SCREEN_HEIGHT - height, width, height))
        for wx in range(x + 12, x + width - 12, 22):
            for wy in range(SCREEN_HEIGHT - height + 14, SCREEN_HEIGHT - 20, 28):
                if rng.random() < 0.2:
                    pygame.draw.rect(s, (135, 115, 70), (wx, wy, 8, 12))
        x += width + 6
    return s


def menu():
    s = background(0)
    font = pygame.font.SysFont("Trebuchet MS", 100, bold=True)
    for text, y in (("BOUNCE", 90), ("CLASSIC", 195)):
        for color, shift in (((10, 8, 30), 7), ((235, 45, 60), 0)):
            picture = font.render(text, True, color)
            s.blit(picture, picture.get_rect(center=(SCREEN_WIDTH // 2 + shift, y + shift)))
    s.blit(ball(0.6, 190), (660, 340))
    return s
