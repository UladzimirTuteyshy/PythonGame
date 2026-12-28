import pygame

import assets
from assets import screen
from constants import *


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
        text = assets.font.render(self.message, True, WHITE)
        screen.blit(text, text.get_rect(center=self.rect.center))
        return any(e.type == pygame.MOUSEBUTTONUP and e.button == 1
                   and self.rect.collidepoint(e.pos) for e in events)
