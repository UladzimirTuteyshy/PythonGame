import pygame

# Звук прыжка
jump_sound = pygame.mixer.Sound('music/jump.mp3')
jump_sound.set_volume(0.2)

# Звук монетки
coin_sound = pygame.mixer.Sound('music/coin_sound.mp3')
coin_sound.set_volume(0.2)

# Звук смерти персонажа
death_sound = pygame.mixer.Sound('music/death_sound.mp3')
death_sound.set_volume(0.2)
