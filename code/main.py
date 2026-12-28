import os
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent.parent)  # все пути считаются от корня проекта

import pygame

from constants import *
import set_images as img
from fonts import font_type, font_type_2, font_type_3, font_type_4
from sounds import jump_sound, coin_sound, death_sound

START_HEALTH = 5
RECORD_FILE = Path("settings.txt")
SITE = "www.bounce-full-version.example"

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_icon(img.icon)
pygame.display.set_caption(TITLE)
clock = pygame.time.Clock()

def load_level_background(path):
    picture = load_full(path)
    picture.fill((90, 90, 110), special_flags=pygame.BLEND_RGB_MULT)  # затемнение
    return picture

# ---------- картинки (convert ускоряет отрисовку) ----------
def load_full(path):
    picture = pygame.image.load(path).convert()
    return pygame.transform.scale(picture, (SCREEN_WIDTH, SCREEN_HEIGHT))


for name in ("wall_img", "platform_img", "portal_img", "goblin_img", "electro_img",
             "docOck_img", "lizard_img", "sandman_img", "coin_img", "health_img", "thorns_img"):
    setattr(img, name, getattr(img, name).convert_alpha())
walk_right = [picture.convert_alpha() for picture in img.walkRight]
walk_left = [picture.convert_alpha() for picture in img.walkLeft]
backgrounds = [load_level_background(path) for path in img.all_background_img]
menu_background = load_full("background_images/intro.png")
pause_background = load_full("background_images/pause_img.jpg")


# ---------- текст и кнопки ----------
def print_text(message, font, x, y, color=WHITE):
    screen.blit(font.render(message, True, color), (x, y))


def print_center(message, font, y, color=WHITE):
    text = font.render(message, True, color)
    screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, y)))


def draw_panel():
    panel = pygame.Surface((820, 560), pygame.SRCALPHA)
    pygame.draw.rect(panel, (0, 0, 0, 180), panel.get_rect(), border_radius=20)
    screen.blit(panel, (115, 35))


class Button:
    def __init__(self, x, y, width, message):
        self.rect = pygame.Rect(x, y, width, 70)
        self.message = message

    def draw(self, events):
        """Рисует кнопку и возвращает True, если по ней щёлкнули."""
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        color = (32, 70, 227) if hovered else (10, 49, 84)
        pygame.draw.rect(screen, color, self.rect, border_radius=14)
        text = font_type.render(self.message, True, WHITE)
        screen.blit(text, text.get_rect(center=self.rect.center))
        return any(e.type == pygame.MOUSEBUTTONUP and e.button == 1
                   and self.rect.collidepoint(e.pos) for e in events)

def make_mask(image, shrink=8):
    """Зона столкновения чуть меньше картинки."""
    width, height = image.get_size()
    small = pygame.transform.smoothscale(image, (width - shrink, height - shrink))
    mask = pygame.mask.Mask((width, height))
    mask.draw(pygame.mask.from_surface(small), (shrink // 2, shrink // 2))
    return mask

# ---------- объекты уровня ----------
class StaticSprite(pygame.sprite.Sprite):
    """Шипы, монеты и порталы: картинка, которая не двигается."""

    def __init__(self, image, **position):
        super().__init__()
        self.image = image
        self.rect = image.get_rect(**position)
        self.mask = make_mask(image)


class Platform(StaticSprite):
    def __init__(self, x, y, move_x, move_y):
        super().__init__(img.platform_img, topleft=(x, y))
        self.move_x = move_x
        self.move_y = move_y
        self.direction = 1
        self.counter = 0

    def update(self):
        self.rect.x += self.direction * self.move_x
        self.rect.y += self.direction * self.move_y
        self.counter += 1
        if abs(self.counter) > 50:
            self.direction *= -1
            self.counter *= -1


class Enemy(StaticSprite):
    def __init__(self, image, x, y, speed, move_x, move_y):
        super().__init__(image, topleft=(x, y))
        self.speed = speed
        self.move_x = move_x
        self.move_y = move_y
        self.counter = 0

    def update(self):
        self.rect.x += self.speed * self.move_x
        self.rect.y += self.speed * self.move_y
        self.counter += 1
        if abs(self.counter) > TILE_SIZE:
            self.speed *= -1
            self.counter *= -1


# символ в файле уровня: (картинка, скорость, по x, по y)
ENEMIES = {
    "G": ("goblin_img", 2, 1, 0),
    "E": ("electro_img", 2, 1, 0),
    "O": ("docOck_img", 3, 0, 1),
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
                    self.walls.append(img.wall_img.get_rect(topleft=(x, y)))
                elif tile == "P":
                    self.start = (x, y)
                elif tile in ENEMIES:
                    name, speed, move_x, move_y = ENEMIES[tile]
                    self.enemies.add(Enemy(getattr(img, name), x, y, speed, move_x, move_y))
                elif tile == "&":
                    self.thorns.add(StaticSprite(img.thorns_img, topleft=(x, y)))
                elif tile == "N":
                    self.exits.add(StaticSprite(img.portal_img, topleft=(x, y - TILE_SIZE // 2)))
                elif tile == "$":
                    center = (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
                    self.coins.add(StaticSprite(img.coin_img, center=center))
                elif tile == "_":
                    self.platforms.add(Platform(x, y, 1, 0))
                elif tile == "|":
                    self.platforms.add(Platform(x, y, 0, 1))

    def update(self):
        self.enemies.update()
        self.platforms.update()

    def draw(self):
        for rect in self.walls:
            screen.blit(img.wall_img, rect)
        for group in (self.enemies, self.thorns, self.exits, self.coins, self.platforms):
            group.draw(screen)


# ---------- персонаж ----------
class Ball:
    def __init__(self, x, y):
        self.image = walk_right[0]
        self.rect = self.image.get_rect(topleft=(x, y))
        self.width, self.height = self.image.get_size()
        self.mask = make_mask(self.image)
        self.vel_y = 0
        self.direction = 1
        self.counter = 0
        self.index = 0
        self.in_air = True
        self.jump_held = False

    def update(self, world):
        """Двигает шарик. Возвращает "alive", "dead" или "finished"."""
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_SPACE] and not self.jump_held and not self.in_air:
            self.vel_y = -15
            self.jump_held = True
            jump_sound.play()
        if not keys[pygame.K_SPACE]:
            self.jump_held = False

        if keys[pygame.K_a]:
            dx, self.direction = -5, -1
        elif keys[pygame.K_d]:
            dx, self.direction = 5, 1

        # анимация
        if dx:
            self.counter += 1
            if self.counter > 12:
                self.counter = 0
                self.index = (self.index + 1) % len(walk_right)
        else:
            self.counter = self.index = 0
        frames = walk_right if self.direction == 1 else walk_left
        self.image = frames[self.index]

        # гравитация
        self.vel_y = min(self.vel_y + 1, 10)
        dy = self.vel_y

        # стены
        self.in_air = True
        for wall in world.walls:
            if wall.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                dx = 0
            if wall.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                if self.vel_y < 0:
                    dy = wall.bottom - self.rect.top
                else:
                    dy = wall.top - self.rect.bottom
                    self.in_air = False
                self.vel_y = 0

        # движущиеся платформы
        for platform in world.platforms:
            if platform.rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                dx = 0
            if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                if abs((self.rect.top + dy) - platform.rect.bottom) < 20:
                    self.vel_y = 0
                    dy = platform.rect.bottom - self.rect.top
                elif abs((self.rect.bottom + dy) - platform.rect.top) < 20:
                    self.rect.bottom = platform.rect.top - 1
                    self.in_air = False
                    dy = 0
                    if platform.move_x:
                        self.rect.x += platform.direction

        self.rect.x += dx
        self.rect.y += dy

        for group in (world.enemies, world.thorns):
            if pygame.sprite.spritecollide(self, group, False, pygame.sprite.collide_mask):
                return "dead"
        if pygame.sprite.spritecollide(self, world.exits, False):
            return "finished"
        return "alive"


# ---------- рекорд ----------
def load_record():
    try:
        return int(RECORD_FILE.read_text().strip())
    except (OSError, ValueError):
        return 0


def save_record(value):
    RECORD_FILE.write_text(str(value))


# ---------- игра и экраны ----------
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
        self.level = 1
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

    def play_music(self, path):
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(self.volume)
        pygame.mixer.music.play(-1)

    def start(self):
        self.new_game()
        self.play_music("music/new_year_music.mp3")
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
        screen.blit(menu_background, (0, 0))
        if self.start_button.draw(events):
            return self.start()
        if self.info_button.draw(events):
            return "info"
        if self.exit_button.draw(events):
            return "quit"
        return "menu"

    def info_screen(self, events):
        screen.blit(pause_background, (0, 0))
        draw_panel()
        print_center("ПРАВИЛА", font_type, 100)
        rules = ("Собирай монетки и прыгай в порталы",
                 "Не касайся злодеев и шипов",
                 "A / D - движение, SPACE - прыжок",
                 "Стрелки влево / вправо - громкость музыки",
                 "ESC - пауза",
                 "Веселись и наслаждайся игрой!")
        for number, rule in enumerate(rules):
            print_center(rule, font_type_2, 180 + number * 50)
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
            coin_sound.play()
            self.level_score += 1
            self.record = max(self.record, self.total)

        screen.blit(backgrounds[self.level - 1], (0, 0))
        self.world.draw()
        screen.blit(self.player.image, self.player.rect)
        hud = pygame.Surface((SCREEN_WIDTH, 40), pygame.SRCALPHA)
        hud.fill((0, 0, 0, 180))
        screen.blit(hud, (0, 0))
        for i in range(self.health):
            screen.blit(img.health_img, (i * 40, 0))
        print_text(f"Уровень {self.level}/{MAX_LEVELS}   Монеты {self.total}", font_type_2, 700, 0)
        
        if pygame.key.get_pressed()[pygame.K_h]:
            for s in [self.player, *self.world.enemies, *self.world.thorns]:
                screen.blit(s.mask.to_surface(setcolor=(0, 255, 0, 150),
                                              unsetcolor=(0, 0, 0, 0)), s.rect)
                
        if result == "dead":
            death_sound.play()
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
        screen.blit(pause_background, (0, 0))
        lines = (f"Монеты: {self.total}", f"Рекорд: {self.record}",
                 f"Уровень: {self.level}", f"Жизни: {self.health}",
                 f"Музыка: {round(self.volume * 100)}%")
        print_text("PAUSE", font_type_3, 100, 50)
        for number, line in enumerate(lines):
            print_text(line, font_type, 100, 180 + number * 55)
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
        screen.blit(pause_background, (0, 0))
        draw_panel()
        print_center("GAME OVER", font_type_3, 130, RED)
        print_center(f"Монеты: {self.total}     Рекорд: {self.record}", font_type, 260)
        print_center(f"Ты дошёл до уровня {self.level}", font_type, 330)
        return self.end_buttons(events, "game_over")

    def demo_end_screen(self, events):
        screen.blit(pause_background, (0, 0))
        draw_panel()
        seconds = self.frames // FPS
        print_center("ДЕМО-ВЕРСИЯ ПРОЙДЕНА!", font_type, 85, GREEN)
        print_center(f"Монеты: {self.total}     Рекорд: {self.record}", font_type_2, 160)
        print_center(f"Смертей: {self.deaths}     Время: {seconds // 60}:{seconds % 60:02}", font_type_2, 205)
        print_center("Чтобы получить больше уровней, купите полную версию на сайте", font_type_2, 280)
        print_center(SITE, font_type_2, 325, (120, 180, 255))
        if self.buy_button.draw(events):
            self.joke_shown = True
        if self.joke_shown:
            print_center("Шутка! Полной версии нет. Спасибо, что сыграли :)", font_type_4, 470)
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