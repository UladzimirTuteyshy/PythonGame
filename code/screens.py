"""Экраны игры. Каждый метод рисует один кадр и возвращает следующее состояние."""
from pathlib import Path

import pygame

import assets
import game as rules
from assets import screen
from constants import *
from ui import Button, draw_card, draw_panel, print_center, print_text

VOLUME_DOWN = (pygame.K_MINUS, pygame.K_KP_MINUS)
VOLUME_UP = (pygame.K_EQUALS, pygame.K_KP_PLUS)
RULES = ("Collect coins and jump into the portal",
         "Do not touch villains or spikes",
         "Arrows or A / D - move,  UP or SPACE - jump",
         "- and + - music volume,  M - mute",
         "Touch a flag to save your place",
         "ESC - pause")


def esc_pressed(events):
    return any(e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE for e in events)


class Screens:
    def __init__(self, game):
        self.game = game
        self.snapshot = screen.copy()
        self.joke_step = 0
        self.missing = 0  # сколько монет не хватило
        self.start_button = Button(435, 300, 180, "START")
        self.info_button = Button(435, 395, 180, "INFO")
        self.exit_button = Button(435, 490, 180, "EXIT")
        self.back_button = Button(420, 490, 210, "BACK")
        self.resume_button = Button(290, 500, 220, "RESUME")
        self.again_button = Button(290, 505, 220, "RESTART")
        self.menu_button = Button(540, 505, 220, "MENU")
        self.pause_menu_button = Button(540, 500, 220, "MENU")
        self.unlock_button = Button(345, 370, 360, f"UNLOCK: {UNLOCK_PRICE} COINS")
        # цена 6-го уровня: ровно столько остаётся, если собрать все монеты
        coins = sum(Path(f"Levels/level{n}.txt").read_text().count("$") for n in range(1, MAX_LEVELS + 1))
        self.full_price = coins - UNLOCK_PRICE
        self.full_button = Button(345, 340, 360, f"UNLOCK: {self.full_price} COINS")
        self.quieter_button = Button(315, 405, 100, "-")
        self.mute_button = Button(430, 405, 190, "MUTE")
        self.louder_button = Button(635, 405, 100, "+")
        self.buy_button = Button(400, 368, 250, "BUY")
        self.states = {"menu": self.menu, "info": self.info, "play": self.play,
                       "pause": self.pause, "game_over": self.game_over,
                       "unlock": self.unlock, "demo_end": self.demo_end}

    def show(self, state, events):
        for event in events:
            if event.type == rules.MUSIC_END:
                self.game.next_track()
            elif event.type == pygame.KEYDOWN:
                if event.key in VOLUME_DOWN + VOLUME_UP:
                    self.game.change_volume(0.05 if event.key in VOLUME_UP else -0.05)
                elif event.key == pygame.K_m:
                    self.game.toggle_mute()
        return self.states[state](events)

    def start_game(self):
        self.joke_step = 0
        self.missing = 0
        return self.game.start()

    def to_menu(self):
        self.game.ensure_theme()
        self.game.save()
        return "menu"

    def menu(self, events):
        screen.blit(assets.menu_background, (0, 0))
        screen.blit(assets.menu_hero, assets.menu_hero.get_rect(center=(795, 465)))
        if self.start_button.draw(events):
            return self.start_game()
        if self.info_button.draw(events):
            return "info"
        if self.exit_button.draw(events):
            return "quit"
        return "menu"

    def info(self, events):
        self.backdrop("HOW TO PLAY")
        for number, rule in enumerate(RULES):
            print_center(rule, assets.font_medium, 200 + number * 52)
        if self.back_button.draw(events) or esc_pressed(events):
            return "menu"
        return "info"

    def play(self, events):
        if esc_pressed(events):
            pygame.mixer.music.pause()
            self.snapshot = screen.copy()
            return "pause"
        state = self.game.step()
        self.draw_level()
        return state

    def draw_level(self):
        game = self.game
        screen.blit(assets.backgrounds[game.level - 1], (0, 0))
        game.world.draw()
        screen.blit(game.player.image, game.player.rect)
        pygame.draw.rect(screen, (10, 12, 34), (0, 0, SCREEN_WIDTH, TILE_SIZE))
        for i in range(game.health):
            screen.blit(assets.health_img, (8 + i * 36, 3))
        print_text(f"LEVEL {game.level}", assets.font_medium, 690, 0)
        print_text(f"COINS {game.coins}", assets.font_medium, 890, 0, GOLD)

    def pause(self, events):
        game = self.game
        screen.blit(self.snapshot, (0, 0))
        draw_panel()
        print_center("PAUSED", assets.font_big, 100)
        music = "off" if game.muted else f"{round(game.volume * 100)}%"
        lines = (f"Coins: {game.coins}     Record: {game.record}",
                 f"Level: {game.level}     Lives: {game.health}", f"Music: {music}")
        for number, line in enumerate(lines):
            print_center(line, assets.font, 205 + number * 65)
        if self.quieter_button.draw(events):
            game.change_volume(-0.1)
        if self.mute_button.draw(events):
            game.toggle_mute()
        if self.louder_button.draw(events):
            game.change_volume(0.1)
        if self.resume_button.draw(events) or esc_pressed(events):
            self.game.ensure_theme()
            return "play"
        if self.pause_menu_button.draw(events):
            return self.to_menu()
        return "pause"

    def backdrop(self, title, color=WHITE):
        screen.blit(assets.plain_background, (0, 0))
        draw_panel()
        print_center(title, assets.font_big, 80, color)

    def end_buttons(self, events, state):
        if self.again_button.draw(events):
            return self.start_game()
        if self.menu_button.draw(events):
            return self.to_menu()
        return state

    def game_over(self, events):
        self.backdrop("GAME OVER", RED)
        print_center(f"Coins: {self.game.coins}     Record: {self.game.record}", assets.font, 250)
        print_center(f"You reached level {self.game.level}", assets.font, 320)
        return self.end_buttons(events, "game_over")

    def not_enough(self, y):
        if self.missing:
            print_center(f"Not enough coins! You need {self.missing} more.", assets.font_medium, y, RED)

    def locked_cards(self, levels):
        left = SCREEN_WIDTH // 2 - (len(levels) * 140 - 20) // 2
        for i, level in enumerate(levels):
            draw_card(left + i * 140, 170, level)

    def unlock(self, events):
        self.backdrop(f"LEVEL {MAX_LEVELS} IS LOCKED", GREEN)
        self.locked_cards((MAX_LEVELS,))
        print_center(f"Your coins: {self.game.coins}", assets.font, 310, GOLD)
        if self.unlock_button.draw(events):
            self.missing = max(0, UNLOCK_PRICE - self.game.coins)
            if not self.missing:
                return self.game.unlock_level()
        self.not_enough(455)
        return self.end_buttons(events, "unlock")

    def demo_end(self, events):
        game = self.game
        seconds = game.frames // FPS
        self.backdrop("DEMO COMPLETE!", GREEN)
        print_center(f"Coins: {game.coins}   Record: {game.record}   Deaths: {game.deaths}   "
                     f"Time: {seconds // 60}:{seconds % 60:02}", assets.font_medium, 137)
        self.locked_cards((MAX_LEVELS + 1, MAX_LEVELS + 2))
        if self.joke_step == 0:  # игрок думает, что снова хватит монет
            print_center(f"Your coins: {game.coins}", assets.font, 295, GOLD)
            if self.full_button.draw(events):
                self.missing = max(0, self.full_price - game.coins)
                if not self.missing:
                    self.joke_step = 1
                    return "demo_end"  # тот же щелчок не должен нажать BUY
            self.not_enough(440)
        else:
            print_center("Coins don't work here! Buy the full version at", assets.font_medium, 295)
            print_center(SITE, assets.font_medium, 332, LINK)
            if self.buy_button.draw(events):
                self.joke_step = 2
        if self.joke_step == 2:
            print_center("Just kidding! There is no full version. Thanks for playing :)",
                         assets.font_small, 465, GOLD)
        return self.end_buttons(events, "demo_end")
