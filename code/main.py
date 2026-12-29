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
        self.start_button = Button(150, 300, 180, "START")
        self.info_button = Button(150, 400, 180, "INFO")
        self.exit_button = Button(150, 500, 180, "EXIT")
        self.back_button = Button(10, 10, 180, "<-- Back")
        self.return_button = Button(550, 350, 210, "RETURN")
        self.menu_button = Button(550, 450, 210, "MENU")
        self.again_button = Button(290, 490, 220, "RESTART")
        self.end_menu_button = Button(540, 490, 220, "MENU")
        self.buy_button = Button(400, 385, 250, "КУПИТЬ")
        self.new_game()

    def new_game(self):
        self.level = int(os.environ.get("LEVEL", 1))
        self.health = START_HEALTH
        self.score = 0        # монеты за пройденные уровни
        self.level_score = 0  # монеты на текущем уровне
        self.deaths = 0
        self.frames = 0
        self.joke_shown = False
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
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                step = 0.1 if event.key == pygame.K_RIGHT else -0.1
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
        screen.blit(assets.pause_background, (0, 0))
        draw_panel()
        print_center("ПРАВИЛА", assets.font, 100)
        rules = ("Собирай монетки и прыгай в порталы",
                 "Не касайся злодеев и шипов",
                 "A / D - движение, SPACE - прыжок",
                 "Стрелки влево / вправо - громкость музыки",
                 "ESC - пауза",
                 "Веселись и наслаждайся игрой!")
        for number, rule in enumerate(rules):
            print_center(rule, assets.font_medium, 180 + number * 50)
        if self.back_button.draw(events) or self.esc_pressed(events):
            return "menu"
        return "info"

    def play_screen(self, events):
        self.change_volume(events)
        if self.esc_pressed(events):
            pygame.mixer.music.pause()
            return "pause"

        self.frames += 1
        self.world.update()
        result = self.player.update(self.world)

        if pygame.sprite.spritecollide(self.player, self.world.coins, True):
            assets.coin_sound.play()
            self.level_score += 1
            self.record = max(self.record, self.total)

        screen.blit(assets.backgrounds[self.level - 1], (0, 0))
        self.world.draw()
        screen.blit(self.player.image, self.player.rect)
        hud = pygame.Surface((SCREEN_WIDTH, 40), pygame.SRCALPHA)
        hud.fill((0, 0, 0, 180))
        screen.blit(hud, (0, 0))
        for i in range(self.health):
            screen.blit(assets.health_img, (i * 40, 0))
        print_text(f"Уровень {self.level}/{MAX_LEVELS}   Монеты {self.total}", assets.font_medium, 700, 0)

        if pygame.key.get_pressed()[pygame.K_h]:  # H: показать зоны столкновения
            for s in [self.player, *self.world.enemies, *self.world.thorns]:
                screen.blit(s.mask.to_surface(setcolor=(0, 255, 0, 150),
                                              unsetcolor=(0, 0, 0, 0)), s.rect)

        if result == "dead":
            assets.death_sound.play()
            self.health -= 1
            self.deaths += 1
            if self.health > 0:
                self.load_level()
            else:
                save_record(self.record)
                self.play_music("music/ha-ha_music.mp3")
                return "game_over"
        elif result == "finished":
            self.score += self.level_score
            self.level_score = 0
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
        screen.blit(assets.pause_background, (0, 0))
        lines = (f"Монеты: {self.total}", f"Рекорд: {self.record}",
                 f"Уровень: {self.level}", f"Жизни: {self.health}",
                 f"Музыка: {round(self.volume * 100)}%")
        print_text("PAUSE", assets.font_big, 100, 50)
        for number, line in enumerate(lines):
            print_text(line, assets.font, 100, 180 + number * 55)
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
        screen.blit(assets.pause_background, (0, 0))
        draw_panel()
        print_center("GAME OVER", assets.font_big, 130, RED)
        print_center(f"Монеты: {self.total}     Рекорд: {self.record}", assets.font, 260)
        print_center(f"Ты дошёл до уровня {self.level}", assets.font, 330)
        return self.end_buttons(events, "game_over")

    def demo_end_screen(self, events):
        screen.blit(assets.pause_background, (0, 0))
        draw_panel()
        seconds = self.frames // FPS
        print_center("ДЕМО-ВЕРСИЯ ПРОЙДЕНА!", assets.font, 85, GREEN)
        print_center(f"Монеты: {self.total}     Рекорд: {self.record}", assets.font_medium, 160)
        print_center(f"Смертей: {self.deaths}     Время: {seconds // 60}:{seconds % 60:02}", assets.font_medium, 205)
        print_center("Чтобы получить больше уровней, купите полную версию на сайте", assets.font_medium, 280)
        print_center(SITE, assets.font_medium, 325, (120, 180, 255))
        if self.buy_button.draw(events):
            self.joke_shown = True
        if self.joke_shown:
            print_center("Шутка! Полной версии нет. Спасибо, что сыграли :)", assets.font_small, 470)
        return self.end_buttons(events, "demo_end")

    def run(self):
        screens = {
            "menu": self.menu_screen,
            "info": self.info_screen,
            "play": self.play_screen,
            "pause": self.pause_screen,
            "game_over": self.game_over_screen,
            "demo_end": self.demo_end_screen,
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
