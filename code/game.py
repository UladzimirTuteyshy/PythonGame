"""Правила игры: уровни, жизни, монеты и музыка. Здесь ничего не рисуется."""
import os

import pygame

import assets
from constants import *
from player import Ball
from storage import load_record, save_record
from world import World

GAME_MUSIC = "music/new_year_music.mp3"
LOSE_MUSIC = "music/ha-ha_music.mp3"


class Game:
    def __init__(self):
        self.record = load_record()
        self.volume = 0.5
        self.new_game()

    def new_game(self):
        # LEVEL=3 в переменных окружения позволяет начать с 3-го уровня (для проверки)
        self.level = max(1, min(MAX_LEVELS, int(os.environ.get("LEVEL", 1))))
        self.health = START_HEALTH
        self.score = 0  # монеты за пройденные уровни
        self.deaths = 0
        self.frames = 0
        self.load_level()

    def load_level(self):
        self.world = World(self.level)
        self.player = Ball(*self.world.start)
        self.level_score = 0  # монеты на текущем уровне

    @property
    def total(self):
        return self.score + self.level_score

    def start(self):
        self.new_game()
        self.play_music(GAME_MUSIC, start=1.1)
        return "play"

    def step(self):
        """Один кадр игры. Возвращает следующее состояние."""
        self.frames += 1
        self.world.update()
        result = self.player.update(self.world)
        if pygame.sprite.spritecollide(self.player, self.world.coins, True):
            assets.coin_sound.play()
            self.level_score += 1
            self.record = max(self.record, self.total)
        if result == "dead":
            return self._lose_life()
        if result == "finished":
            return self._finish_level()
        return "play"

    def _lose_life(self):
        assets.death_sound.play()
        self.health -= 1
        self.deaths += 1
        if self.health > 0:
            self.load_level()
            return "play"
        self.save()
        self.play_music(LOSE_MUSIC)
        return "game_over"

    def _finish_level(self):
        self.score = self.total
        self.level_score = 0
        if self.level == FREE_LEVELS:
            self.save()
            return "unlock"
        if self.level == MAX_LEVELS:
            self.save()
            pygame.mixer.music.stop()
            return "demo_end"
        self._next_level()
        return "play"

    def _next_level(self):
        self.level += 1
        self.health += 1
        self.load_level()

    def unlock_level(self):
        self.score -= UNLOCK_PRICE
        self._next_level()
        return "play"

    def play_music(self, path, start=0.0):
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(self.volume)
        pygame.mixer.music.play(-1, start=start)

    def change_volume(self, step):
        self.volume = max(0.0, min(1.0, round(self.volume + step, 1)))
        pygame.mixer.music.set_volume(self.volume)

    def save(self):
        save_record(self.record)
