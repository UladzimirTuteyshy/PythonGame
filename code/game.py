"""Правила игры: уровни, жизни, монеты и музыка. Здесь ничего не рисуется."""
import os
from pathlib import Path

import pygame

import assets
from constants import *
from player import Ball
from storage import load_record, save_record
from world import World

THEME = "music/theme.wav"
LOSE_MUSIC = "music/ha-ha_music.mp3"
MUSIC_END = pygame.USEREVENT


class Game:
    def __init__(self):
        self.record = load_record()
        self.volume = MUSIC_VOLUME
        self.muted = False
        self.playlist = sorted(p for p in Path("music/custom").glob("*") if p.suffix in (".ogg", ".mp3"))
        self.playlist_on = False
        self.track = 0
        pygame.mixer.music.set_endevent(MUSIC_END)
        self.new_game()
        self.play_track()

    def new_game(self):
        # LEVEL=3 в переменных окружения позволяет начать с 3-го уровня (для проверки)
        self.level = max(1, min(MAX_LEVELS, int(os.environ.get("LEVEL", 1))))
        self.health = START_HEALTH
        self.coins = 0  # не сгорают, пока остаются жизни
        self.deaths = 0
        self.frames = 0
        self.load_level()

    def load_level(self):
        self.world = World(self.level)
        self.spawn = self.world.start  # последняя контрольная точка
        self.player = Ball(*self.spawn)

    def start(self):
        self.new_game()
        self.ensure_theme()
        return "play"

    def step(self):
        """Один кадр игры. Возвращает следующее состояние."""
        self.frames += 1
        self.world.update()
        result = self.player.update(self.world)
        if pygame.sprite.spritecollide(self.player, self.world.coins, True):
            assets.coin_sound.play()
            self.coins += 1
            self.record = max(self.record, self.coins)
        for flag in pygame.sprite.spritecollide(self.player, self.world.checkpoints, False):
            if flag.image is not assets.flag_on_img:
                assets.checkpoint_sound.play()
                self.spawn = flag.rect.topleft
                flag.image = assets.flag_on_img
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
            self._respawn()
            return "play"
        self.save()
        self.playlist_on = False
        self.play_music(LOSE_MUSIC)
        return "game_over"

    def _respawn(self):
        """Злодеи и платформы встают на места, монеты и флажок сохраняются."""
        old = self.world
        self.world = World(self.level)
        self.world.coins = old.coins
        self.world.checkpoints = old.checkpoints
        self.player = Ball(*self.spawn)

    def _finish_level(self):
        assets.level_sound.play()
        if self.level == FREE_LEVELS:
            self.save()
            return "unlock"
        if self.level == MAX_LEVELS:
            self.save()
            return "demo_end"
        self._next_level()
        return "play"

    def _next_level(self):
        self.level += 1
        self.health += 1
        self.load_level()

    def unlock_level(self):
        assets.buy_sound.play()
        self.coins -= UNLOCK_PRICE
        self._next_level()
        return "play"

    def play_music(self, path, start=0.0, loops=-1):
        pygame.mixer.music.load(path)
        self._apply_volume()
        pygame.mixer.music.play(loops, start=start)

    def play_track(self):
        """Свои треки из music/custom играют по очереди, иначе тема из репозитория."""
        self.playlist_on = True
        if not self.playlist:
            self.play_music(THEME)
            return
        path = self.playlist[self.track % len(self.playlist)]
        self.play_music(str(path), loops=0)

    def next_track(self):
        if self.playlist_on and not pygame.mixer.music.get_busy():
            self.track += 1
            self.play_track()

    def ensure_theme(self):
        """Тема звучит и в меню, и в игре без перезапуска."""
        if self.playlist_on:
            pygame.mixer.music.unpause()
        else:
            self.play_track()

    def _apply_volume(self):
        pygame.mixer.music.set_volume(0 if self.muted else self.volume)

    def change_volume(self, step):
        self.muted = False
        self.volume = max(0.0, min(1.0, round(self.volume + step, 2)))
        self._apply_volume()

    def toggle_mute(self):
        self.muted = not self.muted
        self._apply_volume()

    def save(self):
        save_record(self.record)
