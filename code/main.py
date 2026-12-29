import os
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent.parent)  # все пути считаются от корня проекта

import pygame

import assets
from assets import screen
from constants import *
from player import Ball
from storage import load_record, save_record
from ui import Button, print_text, print_center, draw_panel
from world import World

clock = pygame.time.Clock()


class Game:
    def __init__(self):
        self.record = load_record()
        self.volume = 0.5
        self.snapshot = screen.copy()
        self.start_button = Button(435, 300, 180, "START")
        self.info_button = Button(435, 395, 180, "INFO")
        self.exit_button = Button(435, 490, 180, "EXIT")
        self.back_button = Button(420, 490, 210, "BACK")
        self.return_button = Button(290, 490, 220, "RESUME")
        self.menu_button = Button(540, 490, 220, "MENU")
        self.unlock_button = Button(345, 370, 360, f"UNLOCK: {UNLOCK_PRICE} COINS")
        self.six_button = Button(345, 355, 360, "UNLOCK LEVEL 6")
        self.again_button = Button(290, 490, 220, "RESTART")
        self.end_menu_button = Button(540, 490, 220, "MENU")
        self.buy_button = Button(400, 395, 250, "BUY")
        self.new_game()

    def new_game(self):
        self.level = int(os.environ.get("LEVEL", 1))
        self.health = START_HEALTH
        self.score = 0        # монеты за пройденные уровни
        self.level_score = 0  # монеты на текущем уровне
        self.deaths = 0
        self.frames = 0
        self.joke_step = 0
        self.load_level()

    def load_level(self):
        self.world = World(self.level)
        self.player = Ball(*self.world.start)
        self.level_score = 0

    @property
    def total(self):
        return self.score + self.level_score

    def play_music(self, path, start=0.0):
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(self.volume)
        pygame.mixer.music.play(-1, start=start)

    def start(self):
        self.new_game()
        self.play_music("music/new_year_music.mp3", start=1.1)
        return "play"

    def to_menu(self):
        pygame.mixer.music.stop()
        save_record(self.record)
        return "menu"

    def change_volume(self, events):
        down, up = (pygame.K_MINUS, pygame.K_KP_MINUS), (pygame.K_EQUALS, pygame.K_KP_PLUS)
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in down + up:
                step = 0.1 if event.key in up else -0.1
                self.volume = max(0.0, min(1.0, round(self.volume + step, 1)))
                pygame.mixer.music.set_volume(self.volume)

    @staticmethod
    def esc_pressed(events):
        return any(e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE for e in events)

    def menu_screen(self, events):
        screen.blit(assets.menu_background, (0, 0))
        if self.start_button.draw(events):
            return self.start()
        if self.info_button.draw(events):
            return "info"
        if self.exit_button.draw(events):
            return "quit"
        return "menu"

    def info_screen(self, events):
        screen.blit(assets.plain_background, (0, 0))
        draw_panel()
        print_center("HOW TO PLAY", assets.font_big, 100)
        rules = ("Collect coins and jump into the portal",
                 "Do not touch villains or spikes",
                 "Arrows or A / D - move,  UP or SPACE - jump",
                 "- and + keys - music volume",
                 "ESC - pause")
        for number, rule in enumerate(rules):
            print_center(rule, assets.font_medium, 200 + number * 52)
        if self.back_button.draw(events) or self.esc_pressed(events):
            return "menu"
        return "info"

    def play_screen(self, events):
        self.change_volume(events)
        if self.esc_pressed(events):
            pygame.mixer.music.pause()
            self.snapshot = screen.copy()
            return "pause"

        self.frames += 1
        self.world.update()
        result = self.player.update(self.world)
        self.collect_coins()
        self.draw_level()
        if result == "dead":
            return self.lose_life()
        if result == "finished":
            return self.finish_level()
        return "play"

    def collect_coins(self):
        if pygame.sprite.spritecollide(self.player, self.world.coins, True):
            assets.coin_sound.play()
            self.level_score += 1
            self.record = max(self.record, self.total)

    def draw_level(self):
        screen.blit(assets.backgrounds[self.level - 1], (0, 0))
        self.world.draw()
        screen.blit(self.player.image, self.player.rect)
        hud = pygame.Surface((SCREEN_WIDTH, TILE_SIZE))
        hud.fill((10, 12, 34))
        screen.blit(hud, (0, 0))
        for i in range(self.health):
            screen.blit(assets.health_img, (8 + i * 36, 3))
        print_text(f"LEVEL {self.level}", assets.font_medium, 690, 0)
        print_text(f"COINS {self.total}", assets.font_medium, 890, 0, (255, 205, 40))
        if pygame.key.get_pressed()[pygame.K_h]:  # H: показать зоны столкновения
            for s in [self.player, *self.world.enemies, *self.world.thorns]:
                screen.blit(s.mask.to_surface(setcolor=(0, 255, 0, 150),
                                              unsetcolor=(0, 0, 0, 0)), s.rect)

    def lose_life(self):
        assets.death_sound.play()
        self.health -= 1
        self.deaths += 1
        if self.health > 0:
            self.load_level()
            return "play"
        save_record(self.record)
        self.play_music("music/ha-ha_music.mp3")
        return "game_over"

    def finish_level(self):
        self.score += self.level_score
        self.level_score = 0
        if self.level == FREE_LEVELS:
            save_record(self.record)
            return "unlock"
        if self.level == MAX_LEVELS:
            save_record(self.record)
            pygame.mixer.music.stop()
            return "demo_end"
        self.level += 1
        self.health += 1
        self.load_level()
        return "play"

    def pause_screen(self, events):
        self.change_volume(events)
        screen.blit(self.snapshot, (0, 0))
        draw_panel()
        print_center("PAUSED", assets.font_big, 110)
        lines = (f"Coins: {self.total}", f"Record: {self.record}",
                 f"Level: {self.level}", f"Lives: {self.health}",
                 f"Music: {round(self.volume * 100)}%")
        for number, line in enumerate(lines):
            print_center(line, assets.font, 200 + number * 52)
        if self.return_button.draw(events) or self.esc_pressed(events):
            pygame.mixer.music.unpause()
            return "play"
        if self.menu_button.draw(events):
            return self.to_menu()
        return "pause"

    def end_buttons(self, events, state):
        if self.again_button.draw(events):
            return self.start()
        if self.end_menu_button.draw(events):
            return self.to_menu()
        return state

    def game_over_screen(self, events):
        self.change_volume(events)
        screen.blit(assets.plain_background, (0, 0))
        draw_panel()
        print_center("GAME OVER", assets.font_big, 150, RED)
        print_center(f"Coins: {self.total}     Record: {self.record}", assets.font, 280)
        print_center(f"You reached level {self.level}", assets.font, 345)
        return self.end_buttons(events, "game_over")

    def draw_locked(self, levels):
        left = SCREEN_WIDTH // 2 - (len(levels) * 140 - 20) // 2
        for i, level in enumerate(levels):
            card = pygame.Rect(left + i * 140, 175, 120, 100)
            pygame.draw.rect(screen, (44, 52, 104), card, border_radius=16)
            screen.blit(assets.lock_img, assets.lock_img.get_rect(center=(card.centerx, 213)))
            text = assets.font_small.render(f"LEVEL {level}", True, WHITE)
            screen.blit(text, text.get_rect(center=(card.centerx, 255)))

    def unlock_screen(self, events):
        screen.blit(assets.plain_background, (0, 0))
        draw_panel()
        print_center("LEVEL 5 IS LOCKED", assets.font_big, 100, GREEN)
        self.draw_locked((5,))
        print_center(f"Your coins: {self.total}", assets.font, 320, (255, 205, 40))
        if self.total < UNLOCK_PRICE:
            print_center("Not enough coins. Play again and collect more!", assets.font_medium, 405)
        elif self.unlock_button.draw(events):
            self.score -= UNLOCK_PRICE
            self.level += 1
            self.health += 1
            self.load_level()
            return "play"
        return self.end_buttons(events, "unlock")

    def demo_end_screen(self, events):
        screen.blit(assets.plain_background, (0, 0))
        draw_panel()
        seconds = self.frames // FPS
        print_center("DEMO COMPLETE!", assets.font_big, 85, GREEN)
        print_center(f"Coins: {self.total}   Record: {self.record}   Deaths: {self.deaths}   "
                     f"Time: {seconds // 60}:{seconds % 60:02}", assets.font_medium, 145)
        self.draw_locked((6, 7))
        if self.joke_step == 0:  # игрок думает, что снова хватит монет
            print_center(f"Your coins: {self.total}", assets.font, 315, (255, 205, 40))
            if self.six_button.draw(events):
                self.joke_step = 1
        else:
            print_center("Coins don't work here! Buy the full version at", assets.font_medium, 320)
            print_center(SITE, assets.font_medium, 360, (120, 180, 255))
            if self.buy_button.draw(events):
                self.joke_step = 2
        if self.joke_step == 2:
            print_center("Just kidding! There is no full version. Thanks for playing :)",
                         assets.font_small, 478, (255, 205, 40))
        return self.end_buttons(events, "demo_end")

    def run(self):
        screens = {
            "menu": self.menu_screen,
            "info": self.info_screen,
            "play": self.play_screen,
            "pause": self.pause_screen,
            "game_over": self.game_over_screen,
            "demo_end": self.demo_end_screen,
            "unlock": self.unlock_screen,
        }
        state = "menu"
        while state != "quit":
            events = pygame.event.get()
            if any(e.type == pygame.QUIT for e in events):
                break
            state = screens[state](events)
            pygame.display.update()
            clock.tick(FPS)
        save_record(self.record)
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
