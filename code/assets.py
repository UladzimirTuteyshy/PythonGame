"""Окно, картинки, шрифты и звуки: всё загружается один раз при запуске."""
import pygame

import art
from constants import *

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(TITLE)


def load(path, size=None):
    picture = pygame.image.load(path).convert_alpha()
    return pygame.transform.smoothscale(picture, size) if size else picture


def load_sound(path):
    sound = pygame.mixer.Sound(path)
    sound.set_volume(0.2)
    return sound


pygame.display.set_icon(art.ball(0, 64))

tile = (TILE_SIZE, TILE_SIZE)
wall_img = art.wall()
platform_img = art.platform()
portal_img = art.portal()
coin_img = art.coin()
thorns_img = art.spikes()
health_img = art.heart()

goblin_img = load("enemy_img/green_goblin.png", tile)
electro_img = load("enemy_img/electro.png", tile)
drone_img = load("enemy_img/doc_ock.png", tile)
lizard_img = load("enemy_img/lizard.png", tile)
sandman_img = load("enemy_img/sandman.png", tile)

step = 2 * 3.14159 / 11
walk_right = [art.ball(i * step) for i in range(11)]
walk_left = [art.ball(-i * step) for i in range(11)]

menu_background = art.menu()
pause_background = art.background(3)
backgrounds = [art.background(n) for n in range(MAX_LEVELS)]

font = pygame.font.SysFont("Comic Sans MS", 35)
font_medium = pygame.font.SysFont("Comic Sans MS", 30)
font_big = pygame.font.SysFont("Comic Sans MS", 70)
font_small = pygame.font.SysFont("Comic Sans MS", 15)

jump_sound = load_sound("music/jump.mp3")
coin_sound = load_sound("music/coin_sound.mp3")
death_sound = load_sound("music/death_sound.mp3")
