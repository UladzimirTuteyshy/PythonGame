import pygame
from constants import *
from set_images import wall_img, platform_img, portal_img, \
    goblin_img, icon, coin_img, health_img, all_background_img, \
    set_background_img, thorns_img, pause_img, electro_img, \
    docOck_img, sandman_img, lizard_img, walkLeft, walkRight
from fonts import font_type, font_type_2, font_type_3, font_type_4
from sounds import jump_sound, coin_sound, death_sound
import os
from globals import *

# Устанавливаем размеры окна
size = (SCREEN_WIDTH, SCREEN_HEIGHT)
screen = pygame.display.set_mode(size)

# Устанавливаем иконку игры
pygame.display.set_icon(icon)

# Устанавливаем название игры
pygame.display.set_caption(TITLE)

clock = pygame.time.Clock()

pygame.init()

# Устанавливаем фоновый трек
pygame.mixer.init()


# Функция вывода жизней персонажа
def show_health():
    global health
    show = 0
    x = 0
    while show != health:
        screen.blit(health_img, (x, 0))
        x += 40
        show += 1


# Функция вывода текста
def print_text(message, font, x, y, font_color=BLACK):
    text = font.render(message, True, font_color)
    screen.blit(text, (x, y))


# Функция загрузки уровня
def load_level(new_level):
    if os.path.exists(f'Levels/level{new_level}.txt'):
        with open(f'Levels/level{new_level}.txt', 'r') as map_file:
            level_map = []
            for line in map_file:
                line = line.strip()
                level_map.append(line)
        if len(level_map) > 2:
            return level_map
        else:
            quit()
    else:
        print('Cannot open this level!')
        quit()


# Функция для установки нового уровня
def reset_level(new_level):
    enemies_group.empty()
    obstraction_group.empty()
    exit_group.empty()
    platform_group.empty()
    coin_group.empty()
    new_world = World(load_level(new_level))
    player.reset(start_level_x, start_level_y)
    return new_world


# Класс кнопки
class Button:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.inactive_clr = (10, 49, 84)
        self.active_clr = (32, 70, 227)

    def draw(self, x, y, message, action=None):
        mouse_pos = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()
        if x < mouse_pos[0] < x + self.width + 4 and y < mouse_pos[1] < y + self.height + 4:
            pygame.draw.rect(screen, RED, (x - 2, y - 2, self.width + 4, self.height + 4))
            pygame.draw.rect(screen, (15, 15, 167), (x, y, self.width, self.height))
            pygame.draw.rect(screen, self.active_clr, (x + 4, y + 4, self.width - 8, self.height - 8))
            # Проверка нажатия на левую кнопку мыши
            if click[0] == 1 and action is not None:
                if action == quit:
                    pygame.quit()
                action()
        else:
            pygame.draw.rect(screen, (146, 14, 24), (x - 2, y - 2, self.width + 4, self.height + 4))
            pygame.draw.rect(screen, self.inactive_clr, (x, y, self.width, self.height))
            pygame.draw.rect(screen, (17, 88, 150), (x + 6, y + 6, self.width - 12, self.height - 12))
        print_text(message=message, font=font_type, x=x + 10, y=y + 10, font_color=WHITE)


# Класс персонажа
class Ball:
    def __init__(self, x, y):
        self.mask = None
        self.in_air = None
        self.direction = None
        self.vel_y = None
        self.height = None
        self.rect = None
        self.width = None
        self.counter = None
        self.index = None
        self.image = None
        self.reset(x, y)

    def update(self, level_passed):
        global isJumped
        dx = 0
        dy = 0
        walk_cooldown = 12
        col_thresh = 20
        if level_passed == 0:
            key = pygame.key.get_pressed()
            if key[pygame.K_SPACE] and not isJumped and not self.in_air:
                self.vel_y = -15
                isJumped = True
                jump_sound.play()
            if not key[pygame.K_SPACE]:
                isJumped = False
            if key[pygame.K_a]:
                dx -= 5
                self.counter += 1
                self.direction = -1
            elif key[pygame.K_d]:
                dx += 5
                self.counter += 1
                self.direction = 1
            else:
                self.counter = 0
                self.index = 0
                if self.direction == 1:
                    self.image = walkRight[self.index]
                if self.direction == -1:
                    self.image = walkLeft[self.index]

            # handle animation
            if self.counter > walk_cooldown:
                self.counter = 0
                self.index += 1
                if self.index >= len(walkRight):
                    self.index = 0
                if self.direction == 1:
                    self.image = walkRight[self.index]
                if self.direction == -1:
                    self.image = walkLeft[self.index]

            # add gravity
            self.vel_y += 1
            if self.vel_y > 10:
                self.vel_y = 10
            dy += self.vel_y

            # check for collision
            self.in_air = True
            for tile in world.tile_list:
                # check for collision in x direction
                if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0
                # check for collision in y direction
                if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                    # check if below the ground i.e. jumping
                    if self.vel_y < 0:
                        dy = tile[1].bottom - self.rect.top
                        self.vel_y = 0
                    # check if above the ground i.e. falling
                    elif self.vel_y >= 0:
                        dy = tile[1].top - self.rect.bottom
                        self.vel_y = 0
                        self.in_air = False
            for enemy in enemies_group:
                if pygame.sprite.collide_mask(self, enemy):
                    death_sound.play()
                    level_passed = -1
            for obst in obstraction_group:
                if pygame.sprite.collide_mask(self, obst):
                    death_sound.play()
                    level_passed = -1
            if pygame.sprite.spritecollide(self, exit_group, False):
                level_passed = 1
            for platform in platform_group:
                if platform.rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0
                if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                    if abs((self.rect.top + dy) - platform.rect.bottom) < col_thresh:
                        self.vel_y = 0
                        dy = platform.rect.bottom - self.rect.top
                    # check if above platform
                    elif abs((self.rect.bottom + dy) - platform.rect.top) < col_thresh:
                        self.rect.bottom = platform.rect.top - 1
                        self.in_air = False
                        dy = 0
                        # move sideways with the platform
                        if platform.move_x != 0:
                            self.rect.x += platform.move_direction
            self.rect.x += dx
            self.rect.y += dy
        screen.blit(self.image, self.rect)
        return level_passed

    def reset(self, x, y):
        self.index = 0
        self.counter = 0
        self.image = walkRight[self.index]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self.mask = pygame.mask.from_surface(self.image)
        self.vel_y = 0
        self.direction = 0
        self.in_air = True


def get_start_position():
    return start_level_x, start_level_y


class World:
    def __init__(self, data):
        self.tile_list = []
        row_count = 0
        for row in data:
            col_count = 0
            for tile in row:
                if tile == '#':
                    img = wall_img
                    img_rect = img.get_rect()
                    img_rect.x = col_count * TILE_SIZE
                    img_rect.y = row_count * TILE_SIZE
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                if tile == 'P':
                    global start_level_x, start_level_y
                    start_level_x = col_count * TILE_SIZE
                    start_level_y = row_count * TILE_SIZE
                if tile == 'G':
                    new_enemy = Enemy(goblin_img, col_count * TILE_SIZE, row_count * TILE_SIZE, 2, 1, 0)
                    enemies_group.add(new_enemy)
                if tile == 'E':
                    new_enemy = Enemy(electro_img, col_count * TILE_SIZE, row_count * TILE_SIZE, 2, 1, 0)
                    enemies_group.add(new_enemy)
                if tile == 'O':
                    new_enemy = Enemy(docOck_img, col_count * TILE_SIZE, row_count * TILE_SIZE, 3, 0, 1)
                    enemies_group.add(new_enemy)
                if tile == 'L':
                    new_enemy = Enemy(lizard_img, col_count * TILE_SIZE, row_count * TILE_SIZE, 0, 0, 0)
                    enemies_group.add(new_enemy)
                if tile == 'S':
                    new_enemy = Enemy(sandman_img, col_count * TILE_SIZE, row_count * TILE_SIZE, 0, 0, 0)
                    enemies_group.add(new_enemy)
                if tile == '&':
                    obst = Obstruction(col_count * TILE_SIZE, row_count * TILE_SIZE)
                    obstraction_group.add(obst)
                if tile == 'N':
                    exit = Exit(col_count * TILE_SIZE, row_count * TILE_SIZE - (TILE_SIZE // 2))
                    exit_group.add(exit)
                if tile == '$':
                    coin = Coin(col_count * TILE_SIZE + (TILE_SIZE // 2), row_count * TILE_SIZE + (TILE_SIZE // 2))
                    coin_group.add(coin)
                if tile == '_':
                    platform = Platform(col_count * TILE_SIZE, row_count * TILE_SIZE, 1, 0)
                    platform_group.add(platform)
                if tile == '|':
                    platform = Platform(col_count * TILE_SIZE, row_count * TILE_SIZE, 0, 1)
                    platform_group.add(platform)
                col_count += 1
            row_count += 1

    def draw(self):
        for tile in self.tile_list:
            screen.blit(tile[0], tile[1])


class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, move_x, move_y):
        pygame.sprite.Sprite.__init__(self)
        self.image = platform_img
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.move_counter = 0
        self.move_direction = 1
        self.move_x = move_x
        self.move_y = move_y

    def update(self):
        self.rect.x += self.move_direction * self.move_x
        self.rect.y += self.move_direction * self.move_y
        self.move_counter += 1
        if abs(self.move_counter) > 50:
            self.move_direction *= -1
            self.move_counter *= -1


class Enemy(pygame.sprite.Sprite):
    def __init__(self, enemy_image, x, y, move_blocks, move_x, move_y):
        pygame.sprite.Sprite.__init__(self)
        self.image = enemy_image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.mask = pygame.mask.from_surface(self.image)
        # для движения врага
        self.move_direction = move_blocks
        self.move_counter = 0
        self.move_x = move_x
        self.move_y = move_y

    def update(self):
        if self.move_x is not False or self.move_y is not False:
            if self.move_x:
                self.rect.x += self.move_direction
            elif self.move_y:
                self.rect.y += self.move_direction
            self.move_counter += 1
            if abs(self.move_counter) > TILE_SIZE:
                self.move_direction *= -1
                self.move_counter *= -1


class Obstruction(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = thorns_img
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = coin_img
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)


class Exit(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = portal_img
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


enemies_group = pygame.sprite.Group()
obstraction_group = pygame.sprite.Group()
exit_group = pygame.sprite.Group()
coin_group = pygame.sprite.Group()
platform_group = pygame.sprite.Group()
# tiles_group = pygame.sprite.Group()

world = World(load_level(level))
x_start, y_start = get_start_position()
player = Ball(x_start, y_start)

# Создаем кнопки
start_button = Button(180, 70)
exit_button = Button(180, 70)
settings_button = Button(180, 70)
restart_button = Button(210, 70)
return_button = Button(180, 70)
back_to_menu_button = Button(180, 70)


# Функция вывода главного меню
def show_menu():
    global running_the_game, ending, success_in_level, show
    if success_in_level == -1:
        pygame.mixer.music.stop()
    ending = False
    menu_background = pygame.image.load("background_images/intro.png")
    menu_background = pygame.transform.scale(menu_background, (SCREEN_WIDTH, SCREEN_HEIGHT))
    show = True
    while show:
        running_the_game = True
        screen.blit(menu_background, (0, 0))
        start_button.draw(150, 300, "START", start_game)
        settings_button.draw(150, 400, "INFO", print_rules)
        exit_button.draw(150, 500, "EXIT", quit)
        pygame.display.update()
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()


# Главная функция игры
def start_game():
    global scores, isJumped, health, running_the_game, level, show
    show = False
    get_settings()
    running_the_game = True
    while my_game():
        scores = 0
        isJumped = False
        health = 5
    save_results()


# Функция рестарта игры
def restart_the_game():
    global scores, isJumped, health, running_the_game, level, success_in_level, world, ending
    ending = False
    if success_in_level == -1:
        pygame.mixer.music.stop()
    level = 1
    success_in_level = 0
    scores = 0
    world = reset_level(level)
    health = 5
    get_settings()
    running_the_game = True
    while my_game():
        scores = 0
        isJumped = False
        health = 5
    save_results()


# Функция игрового процесса
def my_game():
    global world, success_in_level, player, scores, level, running_the_game, health, paused, start_level_x, \
        start_level_y, start_player_x, start_player_y, volume
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.load('music/new_year_music.mp3')
    pygame.mixer.music.play(-1)
    volume = 0
    level_image = set_background_img(all_background_img[level - 1])
    success_in_level = 0
    while running_the_game:
        clock.tick(FPS)
        screen.blit(level_image, (0, 0))
        world.draw()
        if success_in_level == 0:
            enemies_group.update()
            platform_group.update()
        enemies_group.draw(screen)
        obstraction_group.draw(screen)
        exit_group.draw(screen)
        coin_group.draw(screen)
        platform_group.draw(screen)
        success_in_level = player.update(success_in_level)
        show_health()
        if pygame.sprite.spritecollide(player, coin_group, True):
            coin_sound.play()
            scores += 1
        if success_in_level == -1:
            health -= 1
            if health >= 1:
                world = reset_level(level)

                success_in_level = 0
                scores = 0
            else:
                pygame.mixer.music.stop()
                end_of_the_game()
        # Если игрок прошел уровень
        if success_in_level == 1:
            level += 1
            if level <= MAX_LEVELS:
                health += 1
                level_image = set_background_img(all_background_img[level - 1])
                world = reset_level(level)
                success_in_level = 0
            else:
                end_of_the_game()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            # Изменение громкости фоновой музыки
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    if volume < 1:
                        volume += 0.1
                        pygame.mixer.music.set_volume(volume)
                elif event.key == pygame.K_LEFT:
                    if volume > 0:
                        volume -= 0.1
                        pygame.mixer.music.set_volume(volume)
                if event.key == pygame.K_ESCAPE:
                    pause_the_game()
        pygame.display.update()
    pygame.mixer.music.stop()


# Функция паузы
def pause_the_game():
    global paused
    paused = True
    while paused:
        screen.blit(pause_img, (0, 0))
        achievement_info()
        return_button.draw(550, 450, "RETURN", quit_the_pause)
        back_to_menu_button.draw(550, 550, "MENU", quit_the_pause_and_game)
        pygame.mixer.music.pause()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
        pygame.display.update()
    pygame.mixer.music.unpause()


# Функция при завершении игры/смерти персонажа
def end_of_the_game():
    global success_in_level, ending, volume, running_the_game
    pygame.mixer.music.load("music/ha-ha_music.mp3")
    if success_in_level == -1:
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)
    ending = True
    while ending:
        running_the_game = False
        screen.blit(pause_img, (0, 0))
        achievement_info()
        if success_in_level == 1:
            print_text('Congratulations!', font_type_3, 480, 190, RED)
        elif success_in_level == -1:
            print_text('You are a loser!', font_type_3, 480, 190, RED)
        print_text('GAME OVER', font_type_3, 490, 280, RED)
        print_text('А чтобы получить больше уровней установите себе официальную версию игры!', font_type_4, 100, 600, RED)
        restart_button.draw(550, 450, "RESTART?", restart_the_game)
        back_to_menu_button.draw(550, 530, "MENU", show_menu)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    if volume < 1:
                        volume += 0.1
                        pygame.mixer.music.set_volume(volume)
                elif event.key == pygame.K_LEFT:
                    if volume > 0:
                        volume -= 0.1
                        pygame.mixer.music.set_volume(volume)
        pygame.display.update()


# Функция вывода правил игры
def print_rules():
    global rules
    rules = True
    while rules:
        screen.blit(pause_img, (0, 0))
        print_text("RULES", font_type_2, 320, 200, WHITE)
        print_text("1. Не попадать в ловушки", font_type_2, 300, 240, WHITE)
        print_text("2. Не прикасаться к злодеям", font_type_2, 300, 280, WHITE)
        print_text("3. Собирать монетки", font_type_2, 300, 320, WHITE)
        print_text("4. Прыгать в порталы", font_type_2, 300, 360, WHITE)
        print_text("5. K_LEFT - уменьшить громкость музыки", font_type_2, 300, 400, WHITE)
        print_text("6. K_RIGHT - увеличить громкость музыки", font_type_2, 300, 440, WHITE)
        print_text("7. Веселиться и наслаждаться игрой!", font_type_2, 300, 480, WHITE)
        back_to_menu_button.draw(10, 10, "<-- Back", quit_the_rules)
        pygame.display.update()
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()


# Функция вывода статистики
def achievement_info():
    global scores, maxScores, level, health, volume
    if scores > maxScores:
        maxScores = scores
    print_text("STATISTICS", font_type_3, 100, 50, WHITE)
    print_text("SCORES: " + str(scores), font_type, 100, 150, WHITE)
    print_text("RECORD: " + str(maxScores), font_type, 100, 200, WHITE)
    print_text("LEVEL: " + str(level), font_type, 100, 250, WHITE)
    print_text("HEALTH: " + str(health), font_type, 100, 300, WHITE)
    print_text("MUSIC VOLUME: " + str(int(pygame.mixer.music.get_volume() * 100)) + "%", font_type, 100, 400, WHITE)


# Функция выхода из паузы
def quit_the_pause():
    global paused
    paused = False


# Функция выхода из паузы и из игры
def quit_the_pause_and_game():
    global running_the_game
    running_the_game = False
    quit_the_pause()


# Функция выхода из правил
def quit_the_rules():
    global rules
    rules = False


# Функция сохранения результата
def save_results():
    global maxScores
    with open("settings.txt", 'w') as f:
        f.write(str(maxScores))


# Функция считывания сохраненных данных
def get_settings():
    global maxScores
    with open("settings.txt", 'r') as f:
        maxScores = int(f.readline())


show_menu()

pygame.quit()
quit()
