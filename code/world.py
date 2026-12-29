from pathlib import Path

import pygame

import assets
from assets import screen
from constants import TILE_SIZE
from entities import StaticSprite, Platform, Enemy

# символ в файле уровня: (картинка, скорость, по x, по y)
ENEMIES = {
    "G": ("goblin_img", 2, 1, 0),
    "E": ("electro_img", 2, 1, 0),
    "O": ("drone_img", 3, 0, 1),
    "L": ("lizard_img", 0, 0, 0),
    "S": ("sandman_img", 0, 0, 0),
}


class World:
    def __init__(self, level):
        self.walls = []
        self.start = (0, 0)
        self.enemies = pygame.sprite.Group()
        self.thorns = pygame.sprite.Group()
        self.exits = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()

        lines = Path(f"Levels/level{level}.txt").read_text().splitlines()
        for row, line in enumerate(lines):
            for col, tile in enumerate(line.strip()):
                x, y = col * TILE_SIZE, row * TILE_SIZE
                if tile == "#":
                    self.walls.append(assets.wall_img.get_rect(topleft=(x, y)))
                elif tile == "P":
                    self.start = (x, y)
                elif tile in ENEMIES:
                    name, speed, move_x, move_y = ENEMIES[tile]
                    self.enemies.add(Enemy(getattr(assets, name), x, y, speed, move_x, move_y))
                elif tile == "&":
                    self.thorns.add(StaticSprite(assets.thorns_img, shrink=0, topleft=(x, y)))
                elif tile == "N":
                    self.exits.add(StaticSprite(assets.portal_img, topleft=(x, y - TILE_SIZE // 2)))
                elif tile == "$":
                    center = (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
                    self.coins.add(StaticSprite(assets.coin_img, center=center))
                elif tile == "_":
                    self.platforms.add(Platform(x, y, 1, 0))
                elif tile == "|":
                    self.platforms.add(Platform(x, y, 0, 1))

    def update(self):
        self.enemies.update(self.walls)
        self.platforms.update()

    def draw(self):
        for rect in self.walls:
            screen.blit(assets.wall_img, rect)
        for group in (self.enemies, self.thorns, self.exits, self.coins, self.platforms):
            group.draw(screen)
