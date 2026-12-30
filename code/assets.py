"""Окно, картинки, шрифты и звуки: всё загружается один раз при запуске."""
from pathlib import Path

import pygame

import art
from constants import *

pygame.mixer.pre_init(44100, -16, 2, 512)  # маленький буфер: звуки без задержки
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(TITLE)


def load(path, size=None):
    picture = pygame.image.load(path).convert_alpha()
    return pygame.transform.smoothscale(picture, size) if size else picture


def load_sound(path, volume):
    sound = pygame.mixer.Sound(path)
    sound.set_volume(volume)
    return sound



tile = (TILE_SIZE, TILE_SIZE)
wall_img = art.wall()
platform_img = art.platform()
portal_img = art.portal()
coin_img = art.coin()
thorns_img = art.spikes()
flag_img = art.flag((150, 155, 175))
flag_on_img = art.flag((60, 230, 110))
health_img = art.heart()
lock_img = art.lock()

goblin_img = load("enemy_img/green_goblin.png", tile)
electro_img = load("enemy_img/electro.png", tile)
drone_img = load("enemy_img/doc_ock.png", tile)
lizard_img = load("enemy_img/lizard.png", tile)
sandman_img = load("enemy_img/sandman.png", tile)

# свой герой: положи кадры ball1.png ... ball11.png в папку hero/
hero_files = [Path(f"hero/ball{n}.png") for n in range(1, 12)]
if all(path.exists() for path in hero_files):
    walk_left = [load(str(path), tile) for path in hero_files]
    walk_right = [pygame.transform.flip(frame, True, False) for frame in walk_left]
else:
    step = 2 * 3.14159 / 11
    walk_right = [art.ball(i * step, 1) for i in range(11)]
    walk_left = [art.ball(-i * step, -1) for i in range(11)]
pygame.display.set_icon(walk_left[0])

menu_background = art.menu()
if Path("hero/menu.png").exists():
    menu_hero = load("hero/menu.png", (170, 170))
else:
    menu_hero = pygame.transform.smoothscale(walk_right[0], (170, 170))
plain_background = art.background(0)
backgrounds = [art.background(n) for n in range(MAX_LEVELS)]

font = pygame.font.SysFont("Segoe UI", 32, bold=True)
font_medium = pygame.font.SysFont("Segoe UI", 26, bold=True)
font_big = pygame.font.SysFont("Segoe UI", 64, bold=True)
font_small = pygame.font.SysFont("Segoe UI", 20)

jump_sound = load_sound("music/jump.mp3", 0.25)
coin_sound = load_sound("music/coin.wav", 0.9)
level_sound = load_sound("music/level.wav", 0.6)
checkpoint_sound = load_sound("music/checkpoint.wav", 0.6)
buy_sound = load_sound("music/buy.wav", 0.6)
death_sound = load_sound("music/death_sound.mp3", 0.35)
