"""Точка входа: python code/main.py"""
import os
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent.parent)  # все пути считаются от корня проекта

import pygame

from constants import FPS
from game import Game
from screens import Screens


def main():
    game = Game()
    screens = Screens(game)
    clock = pygame.time.Clock()
    state = "menu"
    while state != "quit":
        events = pygame.event.get()
        if any(e.type == pygame.QUIT for e in events):
            break
        state = screens.show(state, events)
        pygame.display.update()
        clock.tick(FPS)
    game.save()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
