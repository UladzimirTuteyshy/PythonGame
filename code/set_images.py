import pygame
from constants import TILE_SIZE

# Загружаем иконку игры
icon = pygame.image.load("graphics/icon.png")

# Загружаем картинку стен
wall_img = pygame.image.load('levels_graphics/wall1.png')
wall_img = pygame.transform.scale(wall_img, (TILE_SIZE, TILE_SIZE))

# Загрузка картинки двигающихся платформ
platform_img = pygame.image.load('levels_graphics/wall.png')
platform_img = pygame.transform.scale(platform_img, (TILE_SIZE, TILE_SIZE // 2))

# Загрузка картинки портала
portal_img = pygame.image.load('levels_graphics/portal.jpg')
portal_img = pygame.transform.scale(portal_img, (TILE_SIZE, int(TILE_SIZE * 1.5)))

# Загрузка картинки Зеленого Гоблина - G
goblin_img = pygame.image.load('enemy_img/green_goblin.png')
goblin_img = pygame.transform.scale(goblin_img, (TILE_SIZE, TILE_SIZE))

# Загрузка картинки Электро - E
electro_img = pygame.image.load('enemy_img/electro.png')
electro_img = pygame.transform.scale(electro_img, (TILE_SIZE, TILE_SIZE))

# Загрузка картинки Доктора Осьминога - O
docOck_img = pygame.image.load('enemy_img/doc_ock.png')
docOck_img = pygame.transform.scale(docOck_img, (TILE_SIZE, TILE_SIZE))

# Загрузка картинки Ящера - L
lizard_img = pygame.image.load('enemy_img/lizard.png')
lizard_img = pygame.transform.scale(lizard_img, (TILE_SIZE, TILE_SIZE))

# Загрузка картинки Песочного - S
sandman_img = pygame.image.load('enemy_img/sandman.png')
sandman_img = pygame.transform.scale(sandman_img, (TILE_SIZE, TILE_SIZE))

# Загрузка картинки монет
coin_img = pygame.image.load('levels_graphics/coin.png')
coin_img = pygame.transform.scale(coin_img, (TILE_SIZE // 2, TILE_SIZE // 2))

# Картинка приведения, возникающая после смерти персонажа
ghost_img = pygame.image.load("graphics/ghost.png")
ghost_img = pygame.transform.scale(ghost_img, (TILE_SIZE, TILE_SIZE))

# Картинка сердечка
health_img = pygame.image.load("graphics/heart.png")
health_img = pygame.transform.scale(health_img, (30, 30))

# Загрузка картинки на паузе игры
pause_img = pygame.image.load("background_images/pause_img.jpg")

# Загрузка картинки препятствия
thorns_img = pygame.image.load('levels_graphics/igla.png')
thorns_img = pygame.transform.scale(thorns_img, (TILE_SIZE, TILE_SIZE))

# Фоновые картинки
all_background_img = ["background_images/background1.jpg", "background_images/background2.jpg",
                      "background_images/background3.jpg", "background_images/background4.jpg",
                      "background_images/background5.jpg", "background_images/background6.jpg",
                      "background_images/background7.jpg"]


# Загрузка фонового изображения
def set_background_img(image):
    level_image = pygame.image.load(image)
    level_image = pygame.transform.scale(level_image, (1050, 630))
    return level_image


# Загрузка изображения при анимации движения
walkRight = []
walkLeft = []
for num in range(1, 12):
    img_left = pygame.image.load(f'ball_images/ball{num}.png')
    img_left = pygame.transform.scale(img_left, (TILE_SIZE, TILE_SIZE))
    img_right = pygame.transform.flip(img_left, True, False)
    walkLeft.append(img_left)
    walkRight.append(img_right)





