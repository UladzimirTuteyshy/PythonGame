"""Сборка уровня из текстового файла."""
from pathlib import Path

import pygame

import assets
from assets import screen
from constants import TILE_SIZE
from entities import Crawler, Flyer, Platform, StaticSprite, chaos, figure_eight, orbit

# символ в файле уровня: (картинка, траектория полёта)
FLYERS = {"G": ("goblin_img", chaos), "E": ("electro_img", figure_eight), "S": ("sandman_img", orbit)}
CRAWLERS = {"O": "drone_img", "L": "lizard_img"}
PLATFORMS = {"_": (1, 0), "|": (0, 1)}


class World:
    def __init__(self, level):
        self.walls = []
        self.start = (0, 0)
        self.enemies = pygame.sprite.Group()
        self.thorns = pygame.sprite.Group()
        self.exits = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        self.checkpoints = pygame.sprite.Group()
        self.crawl_speed = 1 if level < 4 else 2

        lines = Path(f"Levels/level{level}.txt").read_text().splitlines()
        tiles = [(tile, col * TILE_SIZE, row * TILE_SIZE)
                 for row, line in enumerate(lines) for col, tile in enumerate(line.strip())]
        # сначала стены: ползуны строят по ним свой маршрут
        for tile, x, y in sorted(tiles, key=lambda item: item[0] != "#"):
            self._add(tile, x, y)

    def _add(self, tile, x, y):
        if tile == "#":
            self.walls.append(assets.wall_img.get_rect(topleft=(x, y)))
        elif tile == "P":
            self.start = (x, y)
        elif tile in FLYERS:
            name, path = FLYERS[tile]
            self.enemies.add(Flyer(getattr(assets, name), x, y, path))
        elif tile in CRAWLERS:
            self.enemies.add(Crawler(getattr(assets, CRAWLERS[tile]), x, y, self.crawl_speed, self.walls))
        elif tile in PLATFORMS:
            self.platforms.add(Platform(x, y, *PLATFORMS[tile]))
        elif tile == "&":
            self.thorns.add(StaticSprite(assets.thorns_img, shrink=0, topleft=(x, y)))
        elif tile == "C":
            self.checkpoints.add(StaticSprite(assets.flag_img, topleft=(x, y)))
        elif tile == "N":
            self.exits.add(StaticSprite(assets.portal_img, topleft=(x, y)))
        elif tile == "$":
            center = (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
            self.coins.add(StaticSprite(assets.coin_img, center=center))

    def update(self):
        self.enemies.update(self.walls)
        self.platforms.update(self.walls)

    def draw(self):
        for rect in self.walls:
            screen.blit(assets.wall_img, rect)
        for group in (self.checkpoints, self.thorns, self.exits, self.coins, self.platforms, self.enemies):
            group.draw(screen)
