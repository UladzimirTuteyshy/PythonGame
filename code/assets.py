"""Окно, картинки, шрифты и звуки: всё загружается один раз при запуске."""
import pygame

from constants import *

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(TITLE)


def load(path, size=None):
    picture = pygame.image.load(path).convert_alpha()
    return pygame.transform.smoothscale(picture, size) if size else picture


def load_full(path, shade=None):
    picture = pygame.transform.scale(pygame.image.load(path).convert(), (SCREEN_WIDTH, SCREEN_HEIGHT))
    if shade:
        picture.fill(shade, special_flags=pygame.BLEND_RGB_MULT)
    return picture


def load_sound(path):
    sound = pygame.mixer.Sound(path)
    sound.set_volume(0.2)
    return sound


pygame.display.set_icon(load("graphics/icon.png"))

tile = (TILE_SIZE, TILE_SIZE)
wall_img = load("levels_graphics/wall1.png", tile)
platform_img = load("levels_graphics/wall.png", (TILE_SIZE, TILE_SIZE // 2))
portal_img = load("levels_graphics/portal.jpg", (TILE_SIZE, int(TILE_SIZE * 1.5)))
coin_img = load("levels_graphics/coin.png", (TILE_SIZE // 2, TILE_SIZE // 2))
thorns_img = load("levels_graphics/igla.png", tile)
health_img = load("graphics/heart.png", (30, 30))

goblin_img = load("enemy_img/green_goblin.png", tile)
electro_img = load("enemy_img/electro.png", tile)
drone_img = load("enemy_img/doc_ock.png", tile)
lizard_img = load("enemy_img/lizard.png", tile)
sandman_img = load("enemy_img/sandman.png", tile)

walk_left = [load(f"ball_images/ball{n}.png", tile) for n in range(1, 12)]
walk_right = [pygame.transform.flip(frame, True, False) for frame in walk_left]

menu_background = load_full("background_images/intro.png")
pause_background = load_full("background_images/pause_img.jpg")
backgrounds = [load_full(f"background_images/background{n}.jpg", (90, 90, 110))
               for n in range(1, MAX_LEVELS + 1)]

font = pygame.font.SysFont("Comic Sans MS", 35)
font_medium = pygame.font.SysFont("Comic Sans MS", 30)
font_big = pygame.font.SysFont("Comic Sans MS", 70)
font_small = pygame.font.SysFont("Comic Sans MS", 15)

jump_sound = load_sound("music/jump.mp3")
coin_sound = load_sound("music/coin_sound.mp3")
death_sound = load_sound("music/death_sound.mp3")
