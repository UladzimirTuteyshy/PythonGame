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


def ball(angle, look=1, size=TILE_SIZE):
    """Красный мячик-герой в синей маске. look: 1 смотрит вправо, -1 влево."""
    s = canvas(size, size)
    c = size * K // 2
    pygame.draw.circle(s, (120, 10, 20), (c, c), c)
    pygame.draw.circle(s, (225, 35, 45), (c, c), int(c * 0.88))
    for side in (0, math.pi / 2, math.pi, math.pi * 1.5):  # метки показывают вращение
        x = c + math.cos(angle + side) * c * 0.7
        y = c + math.sin(angle + side) * c * 0.7
        pygame.draw.circle(s, (255, 190, 60), (int(x), int(y)), int(c * 0.09))
    pygame.draw.rect(s, (25, 45, 130), (c * 0.24, c * 0.62, c * 1.52, c * 0.55), border_radius=int(c * 0.27))
    for eye in (0.67, 1.33):
        pygame.draw.circle(s, (255, 255, 255), (int(c * eye), int(c * 0.89)), int(c * 0.18))
        pygame.draw.circle(s, (10, 10, 30), (int(c * (eye + 0.07 * look)), int(c * 0.89)), int(c * 0.09))
    pygame.draw.arc(s, (90, 0, 10), (c * 0.6, c * 0.9, c * 0.8, c * 0.6), math.pi * 1.15, math.pi * 1.85, max(3, c // 12))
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
    s = canvas(TILE_SIZE, TILE_SIZE)
    rect = s.get_rect()
    colors = ((90, 30, 160), (150, 60, 220), (205, 120, 255), (245, 220, 255))
    for i, color in enumerate(colors):
        pygame.draw.ellipse(s, color, rect.inflate(-i * 34, -i * 34))
    return smooth(s)


def heart():
    s = canvas(30, 30)
    for x in (38, 82):
        pygame.draw.circle(s, (230, 40, 70), (x, 42), 32)
    pygame.draw.polygon(s, (230, 40, 70), [(8, 54), (112, 54), (60, 112)])
    pygame.draw.circle(s, (255, 160, 175), (30, 34), 9)
    return smooth(s)


def flag(color):
    s = canvas(TILE_SIZE, TILE_SIZE)
    size = TILE_SIZE * K
    pygame.draw.rect(s, (215, 220, 235), (size // 4, 8, 12, size - 8))
    pygame.draw.polygon(s, color, [(size // 4 + 12, 12), (size - 14, 42), (size // 4 + 12, 76)])
    return smooth(s)


def lock():
    s = canvas(40, 46)
    pygame.draw.circle(s, (200, 205, 225), (80, 62), 46, 16)
    pygame.draw.rect(s, (255, 195, 50), (16, 70, 128, 104), border_radius=20)
    pygame.draw.circle(s, (90, 60, 10), (80, 112), 16)
    pygame.draw.rect(s, (90, 60, 10), (73, 112, 14, 38))
    return smooth(s)


def web(layer, corner, radius, start, end):
    """Паутина из угла: лучи и провисающие кольца."""
    color = (225, 230, 255, 55)
    angles = [start + (end - start) * i / 6 for i in range(7)]

    def point(angle, r):
        return corner[0] + math.cos(angle) * r, corner[1] + math.sin(angle) * r

    for angle in angles:
        pygame.draw.aaline(layer, color, corner, point(angle, radius))
    for ring in range(1, 6):
        r = radius * ring / 6
        for left, right in zip(angles, angles[1:]):
            middle = point((left + right) / 2, r * 0.9)
            pygame.draw.aalines(layer, color, False, [point(left, r), middle, point(right, r)])


def gradient(top, bottom):
    s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
    for y in range(SCREEN_HEIGHT):
        color = [a + (b - a) * y // SCREEN_HEIGHT for a, b in zip(top, bottom)]
        pygame.draw.line(s, color, (0, y), (SCREEN_WIDTH, y))
    return s


def skyline(s, rng, color, low, high, windows=None):
    x = 0
    while x < SCREEN_WIDTH:
        width, height = rng.randrange(60, 130), rng.randrange(low, high)
        roof = SCREEN_HEIGHT - height
        pygame.draw.rect(s, color, (x, roof, width, height))
        if rng.random() < 0.3:  # антенна на крыше
            pygame.draw.line(s, color, (x + width // 2, roof), (x + width // 2, roof - 40), 4)
        if windows:
            for wx in range(x + 12, x + width - 12, 22):
                for wy in range(roof + 14, SCREEN_HEIGHT - 20, 28):
                    if rng.random() < 0.15:
                        pygame.draw.rect(s, windows, (wx, wy, 8, 12))
        x += width


def stars(s, rng, count):
    for _ in range(count):
        position = (rng.randrange(SCREEN_WIDTH), rng.randrange(330))
        pygame.draw.circle(s, (170, 180, 215), position, 1)


def background(number):
    """0 - крыши под луной, 1 - мост на закате, 2 - дождь, 3 - паучье логово."""
    rng = random.Random(number)
    variant, number = number // 4, number % 4
    layer = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    if number == 0:
        s = gradient((10, 40, 44), (34, 96, 82)) if variant else gradient((14, 20, 54), (56, 50, 108))
        stars(s, rng, 90)
        pygame.draw.circle(s, (205, 210, 225), (830, 150), 62)
        pygame.draw.circle(s, (180, 186, 208), (808, 132), 14)
        skyline(s, rng, (36, 36, 84), 160, 330)
        skyline(s, rng, (16, 18, 46), 70, 210, (130, 112, 70))
    elif number == 1:
        s = gradient((60, 32, 78), (168, 82, 62))
        pygame.draw.circle(s, (232, 150, 80), (525, 430), 110)
        skyline(s, rng, (86, 42, 70), 100, 230)
        deck = 500
        for tower in (250, 800):
            pygame.draw.rect(s, (42, 20, 42), (tower - 14, 190, 28, 440))
        for start, end in ((-300, 250), (250, 800), (800, 1350)):
            points = [(start + (end - start) * i / 20, 200 + 270 * (1 - (i / 10 - 1) ** 2)) for i in range(21)]
            pygame.draw.lines(s, (42, 20, 42), False, points, 5)
            for x, y in points[1:-1]:
                pygame.draw.line(s, (42, 20, 42), (x, y), (x, deck), 2)
        pygame.draw.rect(s, (42, 20, 42), (0, deck, SCREEN_WIDTH, 22))
    elif number == 2:
        s = gradient((8, 30, 42), (20, 70, 78))
        skyline(s, rng, (16, 50, 62), 220, 420)
        skyline(s, rng, (4, 14, 22), 90, 240, (150, 70, 130))
        for _ in range(220):
            x, y = rng.randrange(SCREEN_WIDTH), rng.randrange(SCREEN_HEIGHT)
            pygame.draw.aaline(layer, (170, 220, 235, 60), (x, y), (x - 6, y + 18))
    else:
        s = gradient((30, 8, 26), (80, 24, 42))
        stars(s, rng, 40)
        skyline(s, rng, (24, 8, 24), 90, 260, (150, 60, 60))
        web(layer, (525, 310), 300, 0, math.tau)
    left, right, top, bottom = 35, SCREEN_WIDTH - 35, 35, SCREEN_HEIGHT - 35
    quarter = math.pi / 2
    web(layer, (left, top), 270, 0, quarter)
    web(layer, (right, top), 230, quarter, math.pi)
    web(layer, (right, bottom), 250, math.pi, quarter * 3)
    web(layer, (left, bottom), 210, quarter * 3, math.tau)
    web(layer, (rng.randrange(300, 750), top), 130, 0, math.pi)
    s.blit(layer, (0, 0))
    return s


def menu():
    s = background(0)
    font = pygame.font.SysFont("Segoe UI", 120, bold=True)
    for color, shift in (((10, 8, 30), 7), ((235, 45, 60), 0)):
        picture = font.render("SPIDEYBALL", True, color)
        s.blit(picture, picture.get_rect(center=(SCREEN_WIDTH // 2 + shift, 150 + shift)))
    small = pygame.font.SysFont("Segoe UI", 26)
    picture = small.render("Inspired by Nokia's Bounce Classic", True, (200, 208, 255))
    s.blit(picture, picture.get_rect(center=(SCREEN_WIDTH // 2, 240)))
    picture = small.render(f"Created by {AUTHOR}", True, (255, 205, 40))
    s.blit(picture, picture.get_rect(bottomleft=(60, SCREEN_HEIGHT - 45)))
    return s
